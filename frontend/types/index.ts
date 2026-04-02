// API Response Types
export interface ApiResponse<T> {
  data: T;
  status: number;
  message?: string;
}

// User Types
export interface User {
  id: number;
  name: string;
  email: string;
  role: "admin" | "reviewer" | "viewer";
  active: boolean;
  created_at: string;
}

export interface AuthResponse {
  id: number;
  email: string;
  name: string;
  role: string;
  access_token: string;
  token_type: string;
}

// Document Types
export type DocumentStatus =
  | "uploaded"
  | "extracting"
  | "enriching"
  | "ready"
  | "exported"
  | "failed"
  | "cancelled";

export interface Document {
  id: number;
  filename: string;
  document_name?: string;
  outlet_code: string;
  status: DocumentStatus;
  upload_date: string;
  total_pages: number;
  total_records: number;
  approved_records: number;
  error_message?: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentUpload {
  id: number;
  filename: string;
  outlet_code: string;
  status: DocumentStatus;
  total_pages: number;
  upload_date: string;
  created_at: string;
}

// Record Types
export type RecordStatus = "extracted" | "enriched" | "under_review" | "approved" | "rejected";
export type DocumentCategory = "SOA" | "INVOICE" | "CN" | "PAYMENT";

export interface ExtractedRecord {
  id: number;
  document_id: number;
  page_number: number;
  company_name: string;
  outlet_code: string;
  document_category: DocumentCategory;
  debit?: number;
  credit?: number;
  vendor_name: string;
  vendor_code?: string;
  account_code?: string;
  account_description?: string;
  cn_number?: string;
  invoice_number: string;
  date: string;
  total_amount: number;
  confidence: number;
  status: RecordStatus;
  extraction_remarks?: string;
  document_description: string;
  file_name: string;
  created_at: string;
}

export interface RecordUpdatePayload {
  debit?: number;
  credit?: number;
  vendor_code?: string;
  vendor_name?: string;
  account_code?: string;
  account_description?: string;
  document_description?: string;
  status?: RecordStatus;
}

// Vendor Types
export type CreditorType = "TRADE" | "OTHERS";

export interface Vendor {
  id: number;
  vendor_code: string;
  vendor_name: string;
  creditor_type: CreditorType;
  aliases: string[];
  active: boolean;
  created_at: string;
}

export interface VendorCreatePayload {
  vendor_code: string;
  vendor_name: string;
  creditor_type: CreditorType;
  aliases?: string[];
}

// Account Types
export interface Account {
  id: number;
  account_code: string;
  account_description: string;
  account_type: string;
  active: boolean;
  created_at: string;
}

export interface AccountCreatePayload {
  account_code: string;
  account_description: string;
  account_type: string;
}

// Audit Types
export interface AuditLog {
  id: number;
  record_id?: number;
  document_id?: number;
  action: string;
  old_value?: string;
  new_value?: string;
  user_id: number;
  timestamp: string;
}

// Filter Types
export interface RecordFilters {
  document_id?: number;
  vendor_code?: string;
  account_code?: string;
  status?: RecordStatus;
  confidence_min?: number;
  skip?: number;
  limit?: number;
}

export interface DocumentFilters {
  skip?: number;
  limit?: number;
  status?: DocumentStatus;
}

// Dashboard Types
export interface DashboardStats {
  total_documents: number;
  total_records: number;
  pending_review: number;
  approved_records: number;
  records_by_vendor?: Record<string, number>;
  records_by_account?: Record<string, number>;
}
