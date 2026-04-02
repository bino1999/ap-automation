import { create } from "zustand";
import { User, Document, ExtractedRecord } from "@/types";

interface AuthStore {
  user: User | null;
  token: string | null;
  loading: boolean;
  setUser: (user: User | null) => void;
  setToken: (token: string | null) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthStore>((set) => ({
  user: null,
  token: typeof window !== "undefined" ? localStorage.getItem("access_token") : null,
  loading: false,
  setUser: (user) => set({ user }),
  setToken: (token) => {
    if (token) {
      localStorage.setItem("access_token", token);
    } else {
      localStorage.removeItem("access_token");
    }
    set({ token });
  },
  logout: () => {
    localStorage.removeItem("access_token");
    set({ user: null, token: null });
  },
}));

interface DocumentsStore {
  documents: Document[];
  currentDocument: Document | null;
  loading: boolean;
  filters: {
    status?: string;
    category?: string;
    page: number;
    pageSize: number;
  };
  setDocuments: (documents: Document[]) => void;
  setCurrentDocument: (document: Document | null) => void;
  setFilters: (filters: Partial<DocumentsStore["filters"]>) => void;
}

export const useDocumentsStore = create<DocumentsStore>((set) => ({
  documents: [],
  currentDocument: null,
  loading: false,
  filters: {
    page: 1,
    pageSize: 10,
  },
  setDocuments: (documents) => set({ documents }),
  setCurrentDocument: (currentDocument) => set({ currentDocument }),
  setFilters: (filters) =>
    set((state) => ({
      filters: { ...state.filters, ...filters },
    })),
}));

interface RecordsStore {
  records: ExtractedRecord[];
  currentRecord: ExtractedRecord | null;
  selectedRecords: number[];
  loading: boolean;
  filters: {
    vendor?: string;
    account?: string;
    status?: string;
    minConfidence?: number;
    page: number;
    pageSize: number;
  };
  setRecords: (records: ExtractedRecord[]) => void;
  setCurrentRecord: (record: ExtractedRecord | null) => void;
  setSelectedRecords: (ids: number[]) => void;
  setFilters: (filters: Partial<RecordsStore["filters"]>) => void;
}

export const useRecordsStore = create<RecordsStore>((set) => ({
  records: [],
  currentRecord: null,
  selectedRecords: [],
  loading: false,
  filters: {
    page: 1,
    pageSize: 20,
  },
  setRecords: (records) => set({ records }),
  setCurrentRecord: (currentRecord) => set({ currentRecord }),
  setSelectedRecords: (selectedRecords) => set({ selectedRecords }),
  setFilters: (filters) =>
    set((state) => ({
      filters: { ...state.filters, ...filters },
    })),
}));

interface NotificationStore {
  message: string | null;
  type: "success" | "error" | "warning" | "info";
  show: (message: string, type: "success" | "error" | "warning" | "info") => void;
  dismiss: () => void;
}

export const useNotificationStore = create<NotificationStore>((set) => ({
  message: null,
  type: "info",
  show: (message, type) => set({ message, type }),
  dismiss: () => set({ message: null }),
}));

interface UIStore {
  modalsOpen: Record<string, boolean>;
  openModal: (modalName: string) => void;
  closeModal: (modalName: string) => void;
}

export const useUIStore = create<UIStore>((set) => ({
  modalsOpen: {},
  openModal: (modalName) =>
    set((state) => ({
      modalsOpen: { ...state.modalsOpen, [modalName]: true },
    })),
  closeModal: (modalName) =>
    set((state) => ({
      modalsOpen: { ...state.modalsOpen, [modalName]: false },
    })),
}));
