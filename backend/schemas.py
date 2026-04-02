from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ===== Enum Schemas =====

class DocumentStatusEnum(str, Enum):
    UPLOADED = "uploaded"
    EXTRACTING = "extracting"
    ENRICHING = "enriching"
    READY = "ready"
    EXPORTED = "exported"
    FAILED = "failed"


class RecordStatusEnum(str, Enum):
    EXTRACTED = "extracted"
    ENRICHED = "enriched"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"


class DocumentCategoryEnum(str, Enum):
    SOA = "SOA"
    INVOICE = "INVOICE"
    CN = "CN"
    PAYMENT = "PAYMENT"


class CreditorTypeEnum(str, Enum):
    TRADE = "TRADE"
    OTHERS = "OTHERS"


class UserRoleEnum(str, Enum):
    ADMIN = "admin"
    REVIEWER = "reviewer"
    VIEWER = "viewer"


# ===== User Schemas =====

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRoleEnum = UserRoleEnum.VIEWER


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRoleEnum] = None
    active: Optional[bool] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: UserRoleEnum
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Document Schemas =====

class DocumentUploadResponse(BaseModel):
    id: int
    filename: str
    document_name: Optional[str] = None
    outlet_code: str
    status: DocumentStatusEnum
    total_pages: int
    total_records: int
    error_message: Optional[str] = None
    upload_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentStatusResponse(BaseModel):
    id: int
    filename: str
    status: DocumentStatusEnum
    total_pages: int
    total_records: int
    approved_records: int
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class DocumentDetail(BaseModel):
    id: int
    filename: str
    outlet_code: str
    status: DocumentStatusEnum
    upload_date: datetime
    total_pages: int
    total_records: int
    approved_records: int
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentList(BaseModel):
    id: int
    filename: str
    document_name: Optional[str] = None
    outlet_code: str
    status: DocumentStatusEnum
    upload_date: datetime
    total_records: int
    approved_records: int
    uploaded_by_name: Optional[str] = None

    class Config:
        from_attributes = True


# ===== Extracted Record Schemas =====

class ExtractedRecordCreate(BaseModel):
    document_id: int
    page_number: int
    company_name: str
    outlet_code: str
    document_category: DocumentCategoryEnum
    debit: Optional[float] = None
    credit: Optional[float] = None
    vendor_name: str
    cn_number: Optional[str] = None
    invoice_number: str
    date: str  # DD/MM/YYYY
    calculation_trace: Optional[str] = None
    total_amount: float
    document_type: DocumentCategoryEnum
    document_description: str
    confidence: float
    extraction_remarks: Optional[str] = None
    vendor_code: Optional[str] = None
    account_code: Optional[str] = None
    account_description: Optional[str] = None


class ExtractedRecordUpdate(BaseModel):
    debit: Optional[float] = None
    credit: Optional[float] = None
    vendor_code: Optional[str] = None
    vendor_name: Optional[str] = None
    account_code: Optional[str] = None
    account_description: Optional[str] = None
    document_description: Optional[str] = None
    status: Optional[RecordStatusEnum] = None


class ExtractedRecordResponse(BaseModel):
    id: int
    document_id: int
    page_number: int
    company_name: str
    outlet_code: str
    document_category: DocumentCategoryEnum
    debit: Optional[float]
    credit: Optional[float]
    vendor_name: str
    vendor_code: Optional[str]
    account_code: Optional[str]
    account_description: Optional[str]
    cn_number: Optional[str]
    invoice_number: str
    date: str
    total_amount: float
    confidence: float
    status: RecordStatusEnum
    extraction_remarks: Optional[str]
    document_description: Optional[str]
    file_name: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Vendor Master Schemas =====

class VendorMasterCreate(BaseModel):
    vendor_code: str
    vendor_name: str
    creditor_type: CreditorTypeEnum
    aliases: Optional[List[str]] = None


class VendorMasterUpdate(BaseModel):
    vendor_name: Optional[str] = None
    creditor_type: Optional[CreditorTypeEnum] = None
    aliases: Optional[List[str]] = None
    active: Optional[bool] = None


class VendorMasterResponse(BaseModel):
    id: int
    vendor_code: str
    vendor_name: str
    creditor_type: CreditorTypeEnum
    aliases: List[str]
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Account Master Schemas =====

class AccountMasterCreate(BaseModel):
    account_code: str
    account_description: str
    account_type: str


class AccountMasterUpdate(BaseModel):
    account_description: Optional[str] = None
    account_type: Optional[str] = None
    active: Optional[bool] = None


class AccountMasterResponse(BaseModel):
    id: int
    account_code: str
    account_description: str
    account_type: str
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Mapping Rule Schemas =====

class KeywordRuleCreate(BaseModel):
    keyword: str
    account_code: str
    account_description: str
    priority: int = 999
    match_type: str = "keyword"


class KeywordRuleUpdate(BaseModel):
    keyword: Optional[str] = None
    account_code: Optional[str] = None
    account_description: Optional[str] = None
    priority: Optional[int] = None
    match_type: Optional[str] = None


class KeywordRuleResponse(BaseModel):
    id: int
    keyword: str
    account_code: str
    account_description: str
    priority: int
    match_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class VendorAccountMapResponse(BaseModel):
    id: int
    vendor_code: str
    document_type: DocumentCategoryEnum
    description_keyword: Optional[str]
    account_code: str
    priority: int
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Audit Log Schemas =====

class AuditLogResponse(BaseModel):
    id: int
    record_id: Optional[int]
    document_id: Optional[int]
    action: str
    old_value: Optional[str]
    new_value: Optional[str]
    user_id: int
    timestamp: datetime

    class Config:
        from_attributes = True


# ===== Export Schemas =====

class ExportRequest(BaseModel):
    document_id: Optional[int] = None
    format: str = "csv"  # 'csv' or 'excel'
    status: Optional[RecordStatusEnum] = None


class TestVendorMatchRequest(BaseModel):
    vendor_name: str


class TestAccountCodeRequest(BaseModel):
    vendor_code: str
    description: str
    document_type: DocumentCategoryEnum
