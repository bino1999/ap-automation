from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ARRAY, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import enum
from config import settings

# Database engine
engine = create_engine(settings.DATABASE_URL, echo=settings.DEBUG)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class DocumentStatusEnum(str, enum.Enum):
    UPLOADED = "uploaded"
    EXTRACTING = "extracting"
    ENRICHING = "enriching"
    READY = "ready"
    EXPORTED = "exported"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RecordStatusEnum(str, enum.Enum):
    EXTRACTED = "extracted"
    ENRICHED = "enriched"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"


class DocumentCategoryEnum(str, enum.Enum):
    SOA = "SOA"
    INVOICE = "INVOICE"
    CN = "CN"
    PAYMENT = "PAYMENT"


class CreditorTypeEnum(str, enum.Enum):
    TRADE = "TRADE"
    OTHERS = "OTHERS"


class UserRoleEnum(str, enum.Enum):
    ADMIN = "admin"
    REVIEWER = "reviewer"
    VIEWER = "viewer"


# ===== Core Tables =====

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRoleEnum), default=UserRoleEnum.VIEWER)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    documents = relationship("Document", foreign_keys="[Document.uploaded_by]", back_populates="uploaded_by_user")
    audit_logs = relationship("AuditLog", back_populates="user")


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    document_name = Column(String(255), nullable=True)
    outlet_code = Column(String(10), nullable=False)
    status = Column(Enum(DocumentStatusEnum), default=DocumentStatusEnum.UPLOADED)
    upload_date = Column(DateTime, default=datetime.utcnow)
    total_pages = Column(Integer, default=0)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_path = Column(String(500), nullable=False)
    total_records = Column(Integer, default=0)
    approved_records = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    uploaded_by_user = relationship("User", foreign_keys=[uploaded_by])
    created_by_user = relationship("User", foreign_keys=[created_by])
    extracted_records = relationship("ExtractedRecord", back_populates="document", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="document")


class ExtractedRecord(Base):
    __tablename__ = "extracted_records"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    page_number = Column(Integer, nullable=False)
    
    # Auto fields
    company_name = Column(String(255), default="MCT VISION SDN BHD")
    outlet_code = Column(String(10), nullable=False)
    line_items_count = Column(Integer, default=0)
    file_name = Column(String(255), nullable=False)
    
    # Claude extracted fields
    document_category = Column(Enum(DocumentCategoryEnum), nullable=False)
    debit = Column(Float, nullable=True)
    credit = Column(Float, nullable=True)
    vendor_name = Column(String(255), nullable=False)
    cn_number = Column(String(50), nullable=True)
    invoice_number = Column(String(50), nullable=False)
    date = Column(String(10), nullable=False)  # DD/MM/YYYY
    calculation_trace = Column(Text, nullable=True)
    total_amount = Column(Float, nullable=False)
    document_type = Column(Enum(DocumentCategoryEnum), nullable=False)
    document_description = Column(Text, nullable=False)
    confidence = Column(Float, nullable=False)
    extraction_remarks = Column(Text, nullable=True)
    
    # Mapping engine fields
    vendor_code = Column(String(50), nullable=True)
    account_code = Column(String(20), nullable=True)
    account_description = Column(String(255), nullable=True)
    
    # Status and audit
    status = Column(Enum(RecordStatusEnum), default=RecordStatusEnum.EXTRACTED)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    document = relationship("Document", back_populates="extracted_records")
    audit_logs = relationship("AuditLog", back_populates="record")


class VendorMaster(Base):
    __tablename__ = "vendor_master"
    
    id = Column(Integer, primary_key=True, index=True)
    vendor_code = Column(String(50), unique=True, index=True, nullable=False)
    vendor_name = Column(String(255), nullable=False)
    creditor_type = Column(Enum(CreditorTypeEnum), nullable=False)
    aliases = Column(ARRAY(String(255)), default=list)  # PostgreSQL array
    active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (UniqueConstraint('vendor_code', name='uq_vendor_code'),)


class AccountMaster(Base):
    __tablename__ = "account_master"
    
    id = Column(Integer, primary_key=True, index=True)
    account_code = Column(String(20), unique=True, index=True, nullable=False)
    account_description = Column(String(255), nullable=False)
    account_type = Column(String(50), nullable=False)
    active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class VendorAccountMap(Base):
    __tablename__ = "vendor_account_map"
    
    id = Column(Integer, primary_key=True, index=True)
    vendor_code = Column(String(50), ForeignKey("vendor_master.vendor_code"), nullable=False)
    document_type = Column(Enum(DocumentCategoryEnum), nullable=False)
    description_keyword = Column(String(255), nullable=True)
    account_code = Column(String(20), ForeignKey("account_master.account_code"), nullable=False)
    priority = Column(Integer, default=999)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (UniqueConstraint('vendor_code', 'document_type', 'description_keyword', name='uq_vendor_account_map'),)


class KeywordRule(Base):
    __tablename__ = "keyword_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    keyword = Column(String(255), nullable=False, index=True)
    account_code = Column(String(20), ForeignKey("account_master.account_code"), nullable=False)
    account_description = Column(String(255), nullable=False)
    priority = Column(Integer, default=999)
    match_type = Column(String(50), default="keyword")  # 'exact', 'keyword', 'phrase'
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class OutletMapping(Base):
    __tablename__ = "outlet_mapping"
    
    id = Column(Integer, primary_key=True, index=True)
    pattern = Column(String(50), unique=True, nullable=False)
    outlet_code = Column(String(10), nullable=False)
    outlet_name = Column(String(255), nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, ForeignKey("extracted_records.id"), nullable=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    action = Column(String(100), nullable=False)  # 'extract', 'enrich', 'edit', 'approve', 'export'
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    record = relationship("ExtractedRecord", back_populates="audit_logs")
    document = relationship("Document", back_populates="audit_logs")
    user = relationship("User", back_populates="audit_logs")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
