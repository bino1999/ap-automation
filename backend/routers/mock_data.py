from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import (
    get_db, Document, ExtractedRecord, DocumentStatusEnum, RecordStatusEnum,
    VendorMaster, AccountMaster, AuditLog, User
)
from datetime import datetime, timedelta
import random
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/mock", tags=["mock"])


# Sample vendor names
VENDORS = [
    "MCT VISION SDN BHD",
    "Global Supplies Co",
    "Tech Solutions Ltd",
    "Office Equipment Plus",
    "Digital Services Inc",
    "Professional Services Grp",
    "Marketing Bureau",
    "HR Consultants Sdn Bhd",
    "Finance Partners Ltd",
    "Legal Associates",
]

# Sample descriptions
DESCRIPTIONS = [
    "Monthly subscription",
    "Services rendered",
    "Materials supply",
    "Consultation fees",
    "Software license",
    "IT support",
    "Advertising",
    "Delivery service",
    "Training program",
    "Maintenance service",
]


@router.get("/generate-test-data")
async def generate_test_data(
    num_documents: int = 3,
    records_per_doc: int = 15,
    db: Session = Depends(get_db)
):
    """Generate mock documents and records for testing"""
    
    try:
        # Create or get default user
        test_user = db.query(User).filter(User.id == 1).first()
        if not test_user:
            test_user = User(
                id=1,
                name="Test User",
                email="test@example.com",
                hashed_password="hashed_password",
                role="admin"
            )
            db.add(test_user)
            db.flush()
        
        created_docs = []
        created_records = 0
        
        # Create documents
        for doc_idx in range(num_documents):
            document = Document(
                filename=f"test_document_{doc_idx + 1}.pdf",
                outlet_code="F5063",
                status=DocumentStatusEnum.READY,
                file_path=f"uploads/test_document_{doc_idx + 1}.pdf",
                uploaded_by=test_user.id,
                created_by=test_user.id,
                total_pages=1,
                total_records=records_per_doc,
                created_at=datetime.utcnow() - timedelta(days=doc_idx)
            )
            db.add(document)
            db.flush()
            
            # Log document creation
            audit = AuditLog(
                document_id=document.id,
                action="upload",
                user_id=test_user.id,
                timestamp=datetime.utcnow() - timedelta(days=doc_idx)
            )
            db.add(audit)
            
            # Create records for this document
            for rec_idx in range(records_per_doc):
                amount = round(random.uniform(100, 5000), 2)
                is_debit = random.choice([True, False])
                
                record = ExtractedRecord(
                    document_id=document.id,
                    page_number=1,
                    company_name="MCT VISION SDN BHD",
                    outlet_code="F5063",
                    document_category="INVOICE",
                    debit=amount if is_debit else None,
                    credit=amount if not is_debit else None,
                    vendor_name=random.choice(VENDORS),
                    cn_number=None,
                    invoice_number=f"INV-{doc_idx + 1}-{rec_idx + 1:03d}",
                    date=(datetime.utcnow() - timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d'),
                    calculation_trace=None,
                    total_amount=amount,
                    document_type="INVOICE",
                    document_description=random.choice(DESCRIPTIONS),
                    confidence=round(random.uniform(0.7, 1.0), 2),
                    extraction_remarks=None,
                    file_name=document.filename,
                    status=random.choice([RecordStatusEnum.EXTRACTED, RecordStatusEnum.ENRICHED, RecordStatusEnum.APPROVED]),
                    created_by=test_user.id,
                    line_items_count=records_per_doc,
                    vendor_code=f"V{doc_idx}{rec_idx:03d}",
                    account_code=f"ACC-{random.randint(1000, 9999)}",
                    account_description="Sample Account"
                )
                db.add(record)
                db.flush()
                
                # Log record creation
                record_audit = AuditLog(
                    document_id=document.id,
                    record_id=record.id,
                    action="created",
                    user_id=test_user.id,
                    timestamp=datetime.utcnow() - timedelta(days=doc_idx)
                )
                db.add(record_audit)
                created_records += 1
            
            created_docs.append(document.id)
        
        db.commit()
        
        logger.info(f"Generated {num_documents} documents with {created_records} records")
        return {
            "success": True,
            "message": f"Created {num_documents} test documents with {created_records} total records",
            "document_ids": created_docs,
            "total_records": created_records
        }
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error generating mock data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/clear-test-data")
async def clear_test_data(db: Session = Depends(get_db)):
    """Delete all test data"""
    
    try:
        # Delete in correct order due to foreign keys
        db.query(AuditLog).delete()
        db.query(ExtractedRecord).delete()
        db.query(Document).delete()
        db.commit()
        
        logger.info("Cleared all test data")
        return {
            "success": True,
            "message": "All test data cleared"
        }
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error clearing mock data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/data-summary")
async def get_data_summary(db: Session = Depends(get_db)):
    """Get summary of current data"""
    
    try:
        total_docs = db.query(Document).count()
        total_records = db.query(ExtractedRecord).count()
        total_audits = db.query(AuditLog).count()
        
        return {
            "documents": total_docs,
            "records": total_records,
            "audit_logs": total_audits
        }
    
    except Exception as e:
        logger.error(f"Error getting data summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
