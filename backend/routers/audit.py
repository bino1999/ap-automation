from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from models.database import get_db, AuditLog, Document, ExtractedRecord, User
from schemas import AuditLogResponse
from sqlalchemy import desc
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("/", response_model=list[AuditLogResponse])
async def list_audit_logs(
    document_id: int = Query(None),
    record_id: int = Query(None),
    user_id: int = Query(None),
    action: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Full audit trail of all actions"""
    
    query = db.query(AuditLog).order_by(desc(AuditLog.timestamp))
    
    if document_id:
        query = query.filter(AuditLog.document_id == document_id)
    
    if record_id:
        query = query.filter(AuditLog.record_id == record_id)
    
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    
    if action:
        query = query.filter(AuditLog.action == action)
    
    logs = query.offset(skip).limit(limit).all()
    return logs


@router.get("/documents/{document_id}")
async def get_document_audit_trail(
    document_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get audit trail for a specific document"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    logs = db.query(AuditLog).filter(
        AuditLog.document_id == document_id
    ).order_by(desc(AuditLog.timestamp)).offset(skip).limit(limit).all()
    
    return logs


@router.get("/records/{record_id}")
async def get_record_audit_trail(
    record_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get audit trail for a specific record"""
    
    record = db.query(ExtractedRecord).filter(ExtractedRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    logs = db.query(AuditLog).filter(
        AuditLog.record_id == record_id
    ).order_by(desc(AuditLog.timestamp)).offset(skip).limit(limit).all()
    
    return logs
