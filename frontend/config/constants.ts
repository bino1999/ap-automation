export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";
export const APP_NAME = process.env.APP_NAME || "AP Automation";
export const APP_VERSION = process.env.APP_VERSION || "1.0.0";

// API Endpoints
export const API_ENDPOINTS = {
  // Auth
  AUTH_LOGIN: "/auth/login",
  AUTH_REGISTER: "/auth/register",
  AUTH_CURRENT_USER: "/auth/me",

  // Documents
  DOCUMENTS_LIST: "/documents",
  DOCUMENTS_UPLOAD: "/documents/upload",
  DOCUMENTS_GET: (id: number) => `/documents/${id}`,
  DOCUMENTS_DELETE: (id: number) => `/documents/${id}`,
  DOCUMENTS_REPROCESS: (id: number) => `/documents/${id}/reprocess`,

  // Records
  RECORDS_LIST: "/records",
  RECORDS_GET: (id: number) => `/records/${id}`,
  RECORDS_UPDATE: (id: number) => `/records/${id}`,
  RECORDS_APPROVE: (id: number) => `/records/${id}/approve`,
  RECORDS_APPROVE_ALL: "/records/approve-all",
  RECORDS_EXPORT: "/records/export",

  // Vendors
  VENDORS_LIST: "/vendors",
  VENDORS_CREATE: "/vendors",
  VENDORS_GET: (id: number) => `/vendors/${id}`,
  VENDORS_UPDATE: (id: number) => `/vendors/${id}`,
  VENDORS_DELETE: (id: number) => `/vendors/${id}`,

  // Accounts
  ACCOUNTS_LIST: "/accounts",
  ACCOUNTS_CREATE: "/accounts",
  ACCOUNTS_GET: (id: number) => `/accounts/${id}`,
  ACCOUNTS_UPDATE: (id: number) => `/accounts/${id}`,
  ACCOUNTS_DELETE: (id: number) => `/accounts/${id}`,

  // Audit
  AUDIT_LOG: "/audit",

  // Health
  HEALTH: "/health",
};

// Status Colors
export const STATUS_COLORS = {
  uploading: "blue",
  processing: "yellow",
  enriched: "yellow",
  approved: "green",
  rejected: "red",
  under_review: "purple",
  exported: "indigo",
  failed: "red",
} as const;

// Pagination
export const DEFAULT_PAGE_SIZE = 20;
export const PAGE_SIZE_OPTIONS = [10, 20, 50, 100];

// File Upload
export const MAX_FILE_SIZE = 50 * 1024 * 1024; // 50MB
export const MAX_FILES = 5;
export const ACCEPTED_FILE_TYPES = { "application/pdf": [".pdf"] };
