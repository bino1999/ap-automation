from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from models.database import (
    get_db, SessionLocal, Document, ExtractedRecord, DocumentStatusEnum, RecordStatusEnum,
    User, AuditLog
)
from services.extraction import extraction_service
from services.enrichment import EnrichmentService
from services.export import ExportService
from schemas import (
    DocumentUploadResponse, DocumentStatusResponse, DocumentDetail, DocumentList, ExtractedRecordResponse
)
import asyncio
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/documents", tags=["documents"])

# Map of document_id → running asyncio.Task so we can cancel it mid-Gemini-call
_running_tasks: dict[int, asyncio.Task] = {}


@router.post("/upload", response_model=list[DocumentUploadResponse])
async def upload_documents(
    files: list[UploadFile] = File(...),
    document_name: str = Form(None),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """Upload one or more PDF files for processing. Returns immediately; extraction runs in background."""

    results = []

    for file in files:
        try:
            # Validate file
            if not file.filename.endswith('.pdf'):
                raise HTTPException(status_code=400, detail=f"File {file.filename} is not a PDF")

            # Create uploads folder if not exists
            uploads_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
            os.makedirs(uploads_dir, exist_ok=True)

            # Save file using absolute path so background tasks can always find it
            file_path = os.path.join(uploads_dir, file.filename)
            with open(file_path, "wb") as f:
                contents = await file.read()
                f.write(contents)

            logger.info(f"[UPLOAD] ✓ File saved  name={file.filename}  size={len(contents)//1024}KB  path={file_path}")

            # Extract outlet code from filename (expected: MCT_MUTIARA__F5063__AI.pdf)
            outlet_code = "F5063"  # Default; enhance regex to extract from filename

            # Use provided document_name or fall back to filename (without extension)
            effective_name = document_name if document_name and document_name.strip() else os.path.splitext(file.filename)[0]

            # Create document record with UPLOADED status
            document = Document(
                filename=file.filename,
                document_name=effective_name,
                outlet_code=outlet_code,
                status=DocumentStatusEnum.UPLOADED,
                file_path=file_path,
                uploaded_by=1,  # Replace with current_user.id
                created_by=1    # Replace with current_user.id
            )

            db.add(document)
            db.commit()
            db.refresh(document)

            # Log audit
            audit = AuditLog(
                document_id=document.id,
                action="upload",
                user_id=1,  # Replace with current_user.id
                timestamp=datetime.utcnow()
            )
            db.add(audit)
            db.commit()

            doc_id = document.id
            results.append(DocumentUploadResponse.from_orm(document))

            # Schedule extraction as a background task so the response returns immediately
            background_tasks.add_task(_process_document_background, doc_id, file_path)

        except Exception as e:
            logger.error(f"Error uploading {file.filename}: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))

    return results


@router.get("/status/{document_id}", response_model=DocumentStatusResponse)
async def get_document_status(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Poll the current processing status of a document"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.get("/", response_model=list[DocumentList])
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all uploaded documents with status"""

    documents = db.query(Document).order_by(desc(Document.upload_date)).offset(skip).limit(limit).all()
    result = []
    for doc in documents:
        uploader_name = None
        if doc.uploaded_by_user:
            uploader_name = doc.uploaded_by_user.name
        item = DocumentList(
            id=doc.id,
            filename=doc.filename,
            document_name=doc.document_name,
            outlet_code=doc.outlet_code,
            status=doc.status,
            upload_date=doc.upload_date,
            total_records=doc.total_records,
            approved_records=doc.approved_records,
            uploaded_by_name=uploader_name,
        )
        result.append(item)
    return result


@router.get("/{document_id}", response_model=DocumentDetail)
async def get_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Get details of a specific document"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Delete a document and all its extracted records"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete extracted records
    db.query(ExtractedRecord).filter(ExtractedRecord.document_id == document_id).delete()
    
    # Delete document
    db.delete(document)
    db.commit()
    
    return {"message": "Document deleted successfully"}


@router.post("/{document_id}/cancel")
async def cancel_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Cancel a document that is currently being processed, including any live Gemini call."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.status in (DocumentStatusEnum.READY, DocumentStatusEnum.EXPORTED, DocumentStatusEnum.FAILED, DocumentStatusEnum.CANCELLED):
        raise HTTPException(status_code=400, detail=f"Document is already in terminal state: {document.status}")

    # Mark as cancelled in DB first so status polling reflects it immediately
    document.status = DocumentStatusEnum.CANCELLED
    db.commit()

    # Cancel the running asyncio Task — this injects CancelledError at the
    # next await checkpoint inside _process_document (e.g. the Gemini API call)
    task = _running_tasks.pop(document_id, None)
    if task and not task.done():
        task.cancel()
        logger.info(f"[CANCEL] Task cancelled for document {document_id}")
    else:
        logger.info(f"[CANCEL] Document {document_id} marked cancelled (no active task found)")

    return {"message": "Cancelled", "document_id": document_id}


@router.post("/{document_id}/reprocess")
async def reprocess_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Re-run extraction and enrichment on a document"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete old records
    db.query(ExtractedRecord).filter(ExtractedRecord.document_id == document_id).delete()
    db.commit()
    
    # Reprocess
    await _process_document(document_id, document.file_path, db)
    
    return {"message": "Document reprocessing started"}


# ===== INTERNAL FUNCTIONS =====

async def _process_document_background(document_id: int, file_path: str):
    """Background task wrapper — creates its own DB session and cancellable Task."""
    db = SessionLocal()
    try:
        # Wrap in an explicit Task so the cancel endpoint can interrupt Gemini mid-call
        task = asyncio.create_task(_process_document(document_id, file_path, db))
        _running_tasks[document_id] = task
        await task
    except asyncio.CancelledError:
        # cancel endpoint already set status=CANCELLED in the DB; just log and clean up
        logger.info(f"[CANCEL] Processing task cancelled for document {document_id}")
    except Exception as e:
        logger.error(f"Background processing failed for document {document_id}: {str(e)}")
    finally:
        _running_tasks.pop(document_id, None)
        db.close()


async def _process_document(document_id: int, file_path: str, db: Session):
    """Extract and enrich a document"""
    
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        
        # Update status
        document.status = DocumentStatusEnum.EXTRACTING
        db.commit()

        logger.info("━" * 60)
        logger.info(f"[PIPELINE] ▶ START doc_id={document_id}  file={document.filename}")
        logger.info("━" * 60)
        
        # ── STAGE 1: Extraction ───────────────────────────────────────────────
        logger.info(f"[PIPELINE] STAGE 1/3 | Extraction  status=extracting")
        extracted_rows, total_pages, error = await extraction_service.extract_pdf(file_path)
        
        if error:
            logger.error(f"[PIPELINE] STAGE 1/3 | ✗ EXTRACTION FAILED  doc_id={document_id}  error={error}")
            document.status = DocumentStatusEnum.FAILED
            document.error_message = error
            db.commit()
            return
        
        logger.info(f"[PIPELINE] STAGE 1/3 | ✓ Extraction done  rows={len(extracted_rows)}  pages={total_pages}")
        
        document.total_pages = total_pages
        document.status = DocumentStatusEnum.ENRICHING
        db.commit()

        # ── STAGE 2: Store + Enrich records ──────────────────────────────────
        logger.info(f"[PIPELINE] STAGE 2/3 | Enrichment  status=enriching  records_to_enrich={len(extracted_rows)}")
        enrichment_svc = EnrichmentService(db)
        enriched_count = 0
        failed_count = 0
        
        for row in extracted_rows:
            record = ExtractedRecord(
                document_id=document_id,
                page_number=row.get('page_number', 1),
                company_name="MCT VISION SDN BHD",
                outlet_code=document.outlet_code,
                document_category=row.get('document_type', 'INVOICE'),
                debit=row.get('debit'),
                credit=row.get('credit'),
                vendor_name=row.get('vendor_name', ''),
                cn_number=row.get('cn_number'),
                invoice_number=row.get('invoice_number', ''),
                date=row.get('date', ''),
                calculation_trace=row.get('calculation_trace'),
                total_amount=row.get('total_amount', 0),
                document_type=row.get('document_type', 'INVOICE'),
                document_description=row.get('description', ''),
                confidence=row.get('confidence', 0),
                extraction_remarks=row.get('extraction_remarks'),
                file_name=document.filename,
                status=RecordStatusEnum.EXTRACTED,
                created_by=document.uploaded_by,
                line_items_count=len(extracted_rows)
            )
            
            db.add(record)
            db.flush()
            
            # Enrich the record
            try:
                await enrichment_svc.enrich_record(record)
                record.status = RecordStatusEnum.ENRICHED
                enriched_count += 1
            except Exception as enrich_err:
                logger.error(f"[PIPELINE] STAGE 2/3 | ✗ Enrichment failed for record id={record.id}: {enrich_err}")
                failed_count += 1
        
        db.commit()

        logger.info(f"[PIPELINE] STAGE 2/3 | ✓ Enrichment done  enriched={enriched_count}  failed={failed_count}")
        
        # ── STAGE 3: Mark complete ────────────────────────────────────────────
        document.status = DocumentStatusEnum.READY
        document.total_records = len(extracted_rows)
        db.commit()

        logger.info("━" * 60)
        logger.info(f"[PIPELINE] STAGE 3/3 | ✓ COMPLETE  doc_id={document_id}  file={document.filename}")
        logger.info(f"[PIPELINE]            |   rows={len(extracted_rows)}  pages={total_pages}  enriched={enriched_count}  failed={failed_count}")
        logger.info("━" * 60)
        
    except Exception as e:
        logger.error("━" * 60)
        logger.error(f"[PIPELINE] ✗ FATAL  doc_id={document_id}  error={str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        logger.error("━" * 60)
        document.status = DocumentStatusEnum.FAILED
        document.error_message = str(e)
        db.commit()
