import axios, { AxiosInstance, AxiosError } from "axios";
import {
  Document,
  ExtractedRecord,
  Vendor,
  Account,
  AuditLog,
  RecordFilters,
  DocumentFilters,
  VendorCreatePayload,
  AccountCreatePayload,
  RecordUpdatePayload,
  AuthResponse,
  User,
} from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiClient {
  private static instance: ApiClient;
  private client: AxiosInstance;
  private token: string | null = null;

  static getInstance(): ApiClient {
    if (!ApiClient.instance) {
      ApiClient.instance = new ApiClient();
    }
    return ApiClient.instance;
  }

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        "Content-Type": "application/json",
      },
    });

    // Load token from localStorage if available
    if (typeof window !== "undefined") {
      this.token = localStorage.getItem("access_token");
      if (this.token) {
        this.setAuthToken(this.token);
      }
    }

    // Add request interceptor
    this.client.interceptors.request.use((config) => {
      if (this.token) {
        config.headers.Authorization = `Bearer ${this.token}`;
      }
      return config;
    });

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Clear token and redirect to login
          localStorage.removeItem("access_token");
          window.location.href = "/";
        }
        return Promise.reject(error);
      }
    );
  }

  setAuthToken(token: string) {
    this.token = token;
    localStorage.setItem("access_token", token);
    this.client.defaults.headers.common["Authorization"] = `Bearer ${token}`;
  }

  clearAuthToken() {
    this.token = null;
    localStorage.removeItem("access_token");
    delete this.client.defaults.headers.common["Authorization"];
  }

  // ===== Auth =====
  async register(name: string, email: string, password: string, role: string = "reviewer") {
    const response = await this.client.post("/api/auth/register", {
      name,
      email,
      password,
      role,
    });
    return response.data as User;
  }

  async login(email: string, password: string) {
    const response = await this.client.post("/api/auth/login", null, {
      params: { email, password },
    });
    const data = response.data as AuthResponse;
    this.setAuthToken(data.access_token);
    return data;
  }

  async getCurrentUser() {
    const response = await this.client.get("/api/auth/me");
    return response.data as User;
  }

  logout() {
    this.clearAuthToken();
  }

  // ===== Documents =====
  async uploadDocuments(files: File[], documentName?: string) {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append("files", file);
    });
    if (documentName?.trim()) {
      formData.append("document_name", documentName.trim());
    }

    const response = await this.client.post("/api/documents/upload", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data as Document[];
  }

  async getDocuments(filters?: DocumentFilters): Promise<Document[]> {
    const response = await this.client.get("/api/documents", { params: filters });
    return (response.data ?? []) as Document[];
  }

  async getDocument(id: number) {
    const response = await this.client.get(`/api/documents/${id}`);
    return response.data as Document;
  }

  async getDocumentStatus(id: number): Promise<{
    id: number;
    filename: string;
    status: string;
    total_pages: number;
    total_records: number;
    approved_records: number;
    error_message?: string;
  }> {
    const response = await this.client.get(`/api/documents/status/${id}`);
    return response.data;
  }

  async deleteDocument(id: number) {
    const response = await this.client.delete(`/api/documents/${id}`);
    return response.data;
  }

  async cancelDocument(id: number) {
    const response = await this.client.post(`/api/documents/${id}/cancel`);
    return response.data;
  }

  async reprocessDocument(id: number) {
    const response = await this.client.post(`/api/documents/${id}/reprocess`);
    return response.data;
  }

  // ===== Records =====
  async getRecords(filters?: RecordFilters): Promise<ExtractedRecord[]> {
    const response = await this.client.get("/api/records", { params: filters });
    return (response.data ?? []) as ExtractedRecord[];
  }

  async getRecordsCount(filters?: Omit<RecordFilters, "skip" | "limit">): Promise<number> {
    const response = await this.client.get("/api/records/count", { params: filters });
    return (response.data as { total: number }).total;
  }

  async getRecord(id: number) {
    const response = await this.client.get(`/api/records/${id}`);
    return response.data as ExtractedRecord;
  }

  async updateRecord(id: number, payload: RecordUpdatePayload) {
    const response = await this.client.patch(`/api/records/${id}`, payload);
    return response.data as ExtractedRecord;
  }

  async approveRecord(id: number) {
    const response = await this.client.post(`/api/records/${id}/approve`);
    return response.data;
  }

  async deleteRecord(id: number) {
    const response = await this.client.delete(`/api/records/${id}`);
    return response.data;
  }

  async deleteRecords(ids: number[]) {
    const response = await this.client.delete(`/api/records/bulk`, {
      data: { record_ids: ids },
    });
    return response.data;
  }

  async approveAllRecords(documentId: number) {
    const response = await this.client.post("/api/records/approve-all", {
      document_id: documentId,
    });
    return response.data;
  }

  async exportRecords(format: "csv" | "excel" = "csv", documentId?: number, status?: string) {
    const response = await this.client.get("/api/records/export/data", {
      params: { format, document_id: documentId, status },
      responseType: "blob",
    });
    return response.data as Blob;
  }

  // ===== Vendors =====
  async getVendors(filters?: { skip?: number; limit?: number; creditor_type?: string }) {
    const response = await this.client.get("/api/vendors", { params: filters });
    return response.data as Vendor[];
  }

  async getVendor(code: string) {
    const response = await this.client.get(`/api/vendors/${code}`);
    return response.data as Vendor;
  }

  async createVendor(payload: VendorCreatePayload) {
    const response = await this.client.post("/api/vendors", payload);
    return response.data as Vendor;
  }

  async updateVendor(code: string, payload: Partial<VendorCreatePayload>) {
    const response = await this.client.put(`/api/vendors/${code}`, payload);
    return response.data as Vendor;
  }

  async deleteVendor(code: string) {
    const response = await this.client.delete(`/api/vendors/${code}`);
    return response.data;
  }

  // ===== Accounts =====
  async getAccounts(filters?: { skip?: number; limit?: number; account_type?: string }) {
    const response = await this.client.get("/api/accounts", { params: filters });
    return response.data as Account[];
  }

  async getAccount(code: string) {
    const response = await this.client.get(`/api/accounts/${code}`);
    return response.data as Account;
  }

  async createAccount(payload: AccountCreatePayload) {
    const response = await this.client.post("/api/accounts", payload);
    return response.data as Account;
  }

  async updateAccount(code: string, payload: Partial<AccountCreatePayload>) {
    const response = await this.client.put(`/api/accounts/${code}`, payload);
    return response.data as Account;
  }

  // ===== Audit =====
  async getAuditLogs(filters?: {
    document_id?: number;
    record_id?: number;
    user_id?: number;
    action?: string;
    skip?: number;
    limit?: number;
  }) {
    const response = await this.client.get("/api/audit", { params: filters });
    return response.data as AuditLog[];
  }

  async getDocumentAuditTrail(documentId: number, filters?: { skip?: number; limit?: number }) {
    const response = await this.client.get(`/api/audit/documents/${documentId}`, {
      params: filters,
    });
    return response.data as AuditLog[];
  }

  async getRecordAuditTrail(recordId: number, filters?: { skip?: number; limit?: number }) {
    const response = await this.client.get(`/api/audit/records/${recordId}`, { params: filters });
    return response.data as AuditLog[];
  }

  // ===== Mock Data (Testing) =====
  async generateTestData(numDocuments: number = 3, recordsPerDoc: number = 15) {
    const response = await this.client.get("/api/mock/generate-test-data", {
      params: { num_documents: numDocuments, records_per_doc: recordsPerDoc },
    });
    return response.data;
  }

  async clearTestData() {
    const response = await this.client.delete("/api/mock/clear-test-data");
    return response.data;
  }

  async getDataSummary() {
    const response = await this.client.get("/api/mock/data-summary");
    return response.data;
  }

  // ===== Health =====
  async healthCheck() {
    const response = await this.client.get("/health");
    return response.data;
  }
}

// Create singleton instance
export const apiClient = new ApiClient();

export default apiClient;
