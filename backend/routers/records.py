from fastapi import APIRouter, Depends, HTTPException, Query, Body
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from models.database import (
    get_db, ExtractedRecord, RecordStatusEnum, Document, 
    DocumentCategoryEnum, User, AuditLog
)
from schemas import ExtractedRecordResponse, ExtractedRecordUpdate, ExportRequest
from services.export import ExportService
from datetime import datetime
from typing import List
import json
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/records", tags=["records"])


@router.get("/count")
async def count_records(
    document_id: int = Query(None),
    vendor_code: str = Query(None),
    account_code: str = Query(None),
    status: RecordStatusEnum = Query(None),
    confidence_min: float = Query(0.0),
    db: Session = Depends(get_db)
):
    """Return total count of extracted records matching filters"""

    query = db.query(ExtractedRecord)

    if document_id:
        query = query.filter(ExtractedRecord.document_id == document_id)
    if vendor_code:
        query = query.filter(ExtractedRecord.vendor_code == vendor_code)
    if account_code:
        query = query.filter(ExtractedRecord.account_code == account_code)
    if status:
        query = query.filter(ExtractedRecord.status == status)
    if confidence_min:
        query = query.filter(ExtractedRecord.confidence >= confidence_min)

    return {"total": query.count()}


@router.get("/", response_model=list[ExtractedRecordResponse])
async def list_records(
    document_id: int = Query(None),
    vendor_code: str = Query(None),
    account_code: str = Query(None),
    status: RecordStatusEnum = Query(None),
    confidence_min: float = Query(0.0),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all extracted records with filters"""
    
    query = db.query(ExtractedRecord)
    
    if document_id:
        query = query.filter(ExtractedRecord.document_id == document_id)
    if vendor_code:
        query = query.filter(ExtractedRecord.vendor_code == vendor_code)
    if account_code:
        query = query.filter(ExtractedRecord.account_code == account_code)
    if status:
        query = query.filter(ExtractedRecord.status == status)
    if confidence_min:
        query = query.filter(ExtractedRecord.confidence >= confidence_min)
    
    records = query.offset(skip).limit(limit).all()
    return records


@router.get("/{record_id}", response_model=ExtractedRecordResponse)
async def get_record(
    record_id: int,
    db: Session = Depends(get_db)
):
    """Get a single record"""
    
    record = db.query(ExtractedRecord).filter(ExtractedRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    return record


@router.patch("/{record_id}", response_model=ExtractedRecordResponse)
async def update_record(
    record_id: int,
    update: ExtractedRecordUpdate,
    current_user_id: int = 1,  # Replace with actual auth
    db: Session = Depends(get_db)
):
    """Update fields on a record (inline edit)"""
    
    record = db.query(ExtractedRecord).filter(ExtractedRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    # Log old values for audit
    old_record = {
        'vendor_code': record.vendor_code,
        'account_code': record.account_code,
        'debit': record.debit,
        'credit': record.credit
    }
    
    # Update fields
    update_data = update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(record, field, value)
    
    record.updated_at = datetime.utcnow()
    
    # Log changes to audit
    if update_data:
        audit = AuditLog(
            record_id=record_id,
            action="edit",
            old_value=json.dumps(old_record),
            new_value=json.dumps(update_data),
            user_id=current_user_id,
            timestamp=datetime.utcnow()
        )
        db.add(audit)
    
    db.commit()
    db.refresh(record)
    
    return record


@router.post("/{record_id}/approve")
async def approve_record(
    record_id: int,
    current_user_id: int = 1,  # Replace with actual auth
    db: Session = Depends(get_db)
):
    """Approve a single record"""
    
    record = db.query(ExtractedRecord).filter(ExtractedRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    old_status = record.status
    record.status = RecordStatusEnum.APPROVED
    record.reviewed_by = current_user_id
    record.approved_at = datetime.utcnow()
    
    # Log approval
    audit = AuditLog(
        record_id=record_id,
        action="approve",
        old_value=old_status,
        new_value=RecordStatusEnum.APPROVED,
        user_id=current_user_id,
        timestamp=datetime.utcnow()
    )
    db.add(audit)
    db.commit()
    
    return {"message": "Record approved"}


@router.delete("/bulk")
async def bulk_delete_records(
    record_ids: List[int] = Body(..., embed=True),
    current_user_id: int = 1,
    db: Session = Depends(get_db)
):
    """Bulk delete extracted records by a list of IDs"""
    if not record_ids:
        raise HTTPException(status_code=400, detail="No record IDs provided")

    existing = db.query(ExtractedRecord).filter(ExtractedRecord.id.in_(record_ids)).all()
    found_ids = {r.id for r in existing}
    missing = set(record_ids) - found_ids
    if missing:
        raise HTTPException(status_code=404, detail=f"Records not found: {sorted(missing)}")

    # Nullify FK on existing audit logs for all affected records
    db.query(AuditLog).filter(AuditLog.record_id.in_(record_ids)).update(
        {"record_id": None}, synchronize_session=False
    )

    # Log bulk deletion
    audit = AuditLog(
        record_id=None,
        action="bulk_delete",
        old_value=json.dumps({"record_ids": record_ids}),
        new_value=None,
        user_id=current_user_id,
        timestamp=datetime.utcnow()
    )
    db.add(audit)

    db.query(ExtractedRecord).filter(ExtractedRecord.id.in_(record_ids)).delete(
        synchronize_session=False
    )
    db.commit()

    return {"message": f"{len(record_ids)} records deleted", "deleted_ids": record_ids}


@router.delete("/{record_id}")
async def delete_record(
    record_id: int,
    current_user_id: int = 1,  # Replace with actual auth
    db: Session = Depends(get_db)
):
    """Delete a single extracted record"""

    record = db.query(ExtractedRecord).filter(ExtractedRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    # Nullify FK on existing audit logs so the DELETE doesn't violate the FK constraint
    db.query(AuditLog).filter(AuditLog.record_id == record_id).update({"record_id": None})

    # Log deletion (without a record_id since the record will be gone)
    audit = AuditLog(
        record_id=None,
        action="delete",
        old_value=json.dumps({
            "record_id": record_id,
            "vendor_code": record.vendor_code,
            "account_code": record.account_code,
            "invoice_number": record.invoice_number,
            "status": str(record.status),
        }),
        new_value=None,
        user_id=current_user_id,
        timestamp=datetime.utcnow()
    )
    db.add(audit)

    db.delete(record)
    db.commit()

    return {"message": "Record deleted successfully"}


@router.post("/approve-all")
async def approve_all_records(
    document_id: int,
    current_user_id: int = 1,  # Replace with actual auth
    db: Session = Depends(get_db)
):
    """Bulk approve all records for a document"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    records = db.query(ExtractedRecord).filter(
        ExtractedRecord.document_id == document_id,
        ExtractedRecord.status != RecordStatusEnum.APPROVED
    ).all()
    
    count = 0
    for record in records:
        old_status = record.status
        record.status = RecordStatusEnum.APPROVED
        record.reviewed_by = current_user_id
        record.approved_at = datetime.utcnow()
        
        # Log approval
        audit = AuditLog(
            record_id=record.id,
            action="approve",
            old_value=str(old_status),
            new_value=str(RecordStatusEnum.APPROVED),
            user_id=current_user_id,
            timestamp=datetime.utcnow()
        )
        db.add(audit)
        count += 1
    
    db.commit()
    
    # Update document
    document.approved_records = len(records)
    db.commit()
    
    return {"message": f"{count} records approved"}


@router.get("/export/data")
async def export_records(
    format: str = Query("csv", pattern="^(csv|excel)$"),
    document_id: int = Query(None),
    status: RecordStatusEnum = Query(None),
    db: Session = Depends(get_db)
):
    """Export records as CSV or Excel"""
    
    try:
        query = db.query(ExtractedRecord)
        
        if document_id:
            query = query.filter(ExtractedRecord.document_id == document_id)
        if status:
            query = query.filter(ExtractedRecord.status == status)
        
        records = query.all()
        
        if not records:
            raise HTTPException(status_code=404, detail="No records to export")
        
        export_svc = ExportService(db)
        
        if format == "csv":
            output = export_svc.export_to_csv(records)
            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="text/csv",
                headers={"Content-Disposition": "attachment;filename=ap_records.csv"}
            )
        else:  # excel
            output = export_svc.export_to_excel(records)
            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": "attachment;filename=ap_records.xlsx"}
            )
    
    except Exception as e:
        logger.error(f"Export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
