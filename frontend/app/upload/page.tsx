'use client';

import { useState, useCallback, useRef } from 'react';
import { Layout, UploadZone, Card } from '@components';
import { ApiClient } from '@services/api';
import { useDocumentsStore } from '@store';
import Link from 'next/link';
import toast from 'react-hot-toast';

type ProcessingStage = 'pending' | 'uploading' | 'extracting' | 'enriching' | 'ready' | 'failed' | 'cancelled';

interface UploadProgress {
  fileName: string;
  stage: ProcessingStage;
  totalPages: number;
  totalRecords: number;
  errorMessage?: string;
  documentId?: number;
}

const STAGE_LABELS: Record<ProcessingStage, string> = {
  pending: 'Pending',
  uploading: 'Uploading file...',
  extracting: 'Extracting data with AI...',
  enriching: 'Enriching records...',
  ready: 'Complete',
  failed: 'Failed',
  cancelled: 'Cancelled',
};

const STAGE_BADGE_CLASS: Partial<Record<ProcessingStage, string>> = {
  ready: 'bg-green-100 text-green-700',
  failed: 'bg-red-100 text-red-700',
  cancelled: 'bg-gray-100 text-gray-600',
};

const STAGE_BADGE_LABEL: Partial<Record<ProcessingStage, string>> = {
  ready: '✓ Complete',
  failed: '✗ Failed',
  cancelled: '⊘ Cancelled',
};

const STAGE_BAR_CLASS: Partial<Record<ProcessingStage, string>> = {
  failed: 'bg-red-500',
  ready: 'bg-green-500',
  cancelled: 'bg-gray-400',
};

const STAGE_PERCENT: Record<ProcessingStage, number> = {
  pending: 0,
  uploading: 20,
  extracting: 50,
  enriching: 80,
  ready: 100,
  failed: 100,
  cancelled: 100,
};

export default function UploadPage() {
  const [uploads, setUploads] = useState<UploadProgress[]>([]);
  const [uploading, setUploading] = useState(false);
  const [documentName, setDocumentName] = useState('');
  const { setDocuments } = useDocumentsStore();
  const pollTimers = useRef<Record<number, ReturnType<typeof setTimeout>>>({});

  const stopPolling = (docId: number) => {
    if (pollTimers.current[docId]) {
      clearTimeout(pollTimers.current[docId]);
      delete pollTimers.current[docId];
    }
  };

  const handleCancel = useCallback(async (docId: number, fileIndex: number) => {
    try {
      stopPolling(docId);
      const api = ApiClient.getInstance();
      await api.cancelDocument(docId);
      setUploads((prev) => {
        const updated = [...prev];
        updated[fileIndex] = { ...updated[fileIndex], stage: 'cancelled' };
        return updated;
      });
      toast('Processing cancelled', { icon: '⊘' });
    } catch {
      toast.error('Failed to cancel processing');
    }
  }, []);

  const pollStatus = useCallback(
    (docId: number, fileIndex: number, attempt = 0) => {
      const api = ApiClient.getInstance();
      const MAX_ATTEMPTS = 90; // 3 minutes at 2s intervals

      const run = async () => {
        try {
          const status = await api.getDocumentStatus(docId);
          const stage = status.status as ProcessingStage;

          setUploads((prev) => {
            const updated = [...prev];
            updated[fileIndex] = {
              ...updated[fileIndex],
              stage,
              totalPages: status.total_pages,
              totalRecords: status.total_records,
              errorMessage: status.error_message,
            };
            return updated;
          });

          if (stage === 'ready') {
            toast.success(
              `${status.filename}: ${status.total_records} record(s) extracted`
            );
            // Refresh documents list
            const docs = await api.getDocuments({ skip: 0, limit: 100 });
            setDocuments(docs ?? []);
          } else if (stage === 'failed') {
            toast.error(`Processing failed: ${status.error_message || 'Unknown error'}`);
          } else if (stage === 'cancelled') {
            // Already handled by handleCancel; nothing extra to do
          } else if (attempt < MAX_ATTEMPTS) {
            pollTimers.current[docId] = setTimeout(
              () => pollStatus(docId, fileIndex, attempt + 1),
              2000
            );
          }
        } catch {
          if (attempt < MAX_ATTEMPTS) {
            pollTimers.current[docId] = setTimeout(
              () => pollStatus(docId, fileIndex, attempt + 1),
              3000
            );
          }
        }
      };

      run();
    },
    [setDocuments]
  );

  const handleFiles = useCallback(
    async (files: File[]) => {
      setUploading(true);

      const newUploads: UploadProgress[] = files.map((file) => ({
        fileName: file.name,
        stage: 'pending',
        totalPages: 0,
        totalRecords: 0,
      }));
      setUploads(newUploads);

      const api = ApiClient.getInstance();

      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        try {
          setUploads((prev) => {
            const updated = [...prev];
            updated[i] = { ...updated[i], stage: 'uploading' };
            return updated;
          });

          const response = await api.uploadDocuments([file], documentName || undefined);
          const uploaded = response?.[0];

          if (uploaded) {
            setUploads((prev) => {
              const updated = [...prev];
              updated[i] = {
                ...updated[i],
                stage: (uploaded.status as ProcessingStage) ?? 'extracting',
                documentId: uploaded.id,
                totalPages: uploaded.total_pages ?? 0,
                totalRecords: (uploaded as any).total_records ?? 0,
              };
              return updated;
            });

            // Start polling for background processing status
            pollTimers.current[uploaded.id] = setTimeout(
              () => pollStatus(uploaded.id, i),
              1500
            );
          }
        } catch (error) {
          setUploads((prev) => {
            const updated = [...prev];
            updated[i] = { ...updated[i], stage: 'failed', errorMessage: 'Upload failed' };
            return updated;
          });
          toast.error(`Failed to upload ${file.name}`);
          console.error(error);
        }
      }

      setUploading(false);
    },
    [pollStatus]
  );

  return (
    <Layout>
      <div className="space-y-6 max-w-4xl">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Upload Documents</h1>
          <p className="text-gray-600 mt-2">Upload PDF invoices for processing</p>
        </div>

        {/* Upload Zone */}
        <Card>
          {/* Document Name Input */}
          <div className="mb-4">
            <label htmlFor="document-name" className="block text-sm font-medium text-gray-700 mb-1">
              Document Name <span className="text-gray-400 font-normal">(optional — defaults to filename)</span>
            </label>
            <input
              id="document-name"
              type="text"
              value={documentName}
              onChange={(e) => setDocumentName(e.target.value)}
              placeholder="e.g. July 2025 Invoice Batch"
              disabled={uploading}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
            />
          </div>
          <UploadZone
            onFilesSelected={handleFiles}
            disabled={uploading}
            maxFiles={5}
            maxFileSize={50 * 1024 * 1024}
          />
        </Card>

        {/* Upload Progress */}
        {uploads.length > 0 && (
          <Card title="Processing Status">
            <div className="space-y-4">
              {uploads.map((upload) => {
                const pct = STAGE_PERCENT[upload.stage];
                const stageOrder: ProcessingStage[] = [
                  'uploading',
                  'extracting',
                  'enriching',
                  'ready',
                ];
                const currentIdx = stageOrder.indexOf(upload.stage);
                const badgeClass = STAGE_BADGE_CLASS[upload.stage] ?? 'bg-blue-100 text-blue-700';
                const badgeLabel = STAGE_BADGE_LABEL[upload.stage] ?? '⏳ Processing';
                const barClass = STAGE_BAR_CLASS[upload.stage] ?? 'bg-blue-500';
                const pageLabel =
                  upload.totalPages === 1 ? '1 page' : `${upload.totalPages} pages`;
                const recordLabel =
                  upload.totalRecords === 1 ? '1 record' : `${upload.totalRecords} records`;
                return (
                  <div key={upload.documentId ?? upload.fileName} className="border rounded-lg p-4 space-y-3">
                    {/* Header */}
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-medium text-sm truncate max-w-xs">
                        {upload.fileName}
                      </span>
                      <div className="flex items-center gap-2 flex-shrink-0">
                        {/* Cancel button — shown only while processing */}
                        {upload.documentId && !['ready', 'failed', 'cancelled'].includes(upload.stage) && (
                          <button
                            onClick={() => handleCancel(upload.documentId!, uploads.indexOf(upload))}
                            className="text-xs px-2 py-1 rounded border border-gray-300 text-gray-600 hover:bg-red-50 hover:border-red-300 hover:text-red-600 transition-colors"
                          >
                            Cancel
                          </button>
                        )}
                        <span className={`text-xs font-medium px-2 py-1 rounded-full ${badgeClass}`}>
                          {badgeLabel}
                        </span>
                      </div>
                    </div>

                    {/* Stage pipeline */}
                    <div className="flex items-center gap-1 text-xs">
                      {(['uploading', 'extracting', 'enriching', 'ready'] as ProcessingStage[]).map(
                        (s, si) => {
                          const isDone = currentIdx > si;
                          const isActive = currentIdx === si;
                          let chipClass = 'bg-gray-100 text-gray-400';
                          if (isDone) chipClass = 'bg-green-100 text-green-700';
                          else if (isActive) chipClass = 'bg-blue-100 text-blue-700 animate-pulse';
                          return (
                            <span key={s} className="flex items-center gap-1">
                              <span className={`px-2 py-0.5 rounded ${chipClass}`}>
                                {s.charAt(0).toUpperCase() + s.slice(1)}
                              </span>
                              {si < 3 && <span className="text-gray-300">→</span>}
                            </span>
                          );
                        }
                      )}
                    </div>

                    {/* Progress bar */}
                    <div className="w-full bg-gray-200 rounded-full h-1.5">
                      <div
                        className={`h-1.5 rounded-full transition-all duration-700 ${barClass}`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>

                    {/* Status message */}
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-gray-500">
                        {upload.stage === 'failed'
                          ? upload.errorMessage ?? 'Processing failed'
                          : STAGE_LABELS[upload.stage]}
                        {upload.stage === 'ready' && upload.totalPages > 0 && (
                          <span className="ml-1 text-gray-400">({pageLabel})</span>
                        )}
                      </span>
                      {upload.stage === 'ready' && (
                        <span className="font-medium text-green-700">
                          {recordLabel} extracted
                        </span>
                      )}
                    </div>

                    {/* Review link */}
                    {upload.stage === 'ready' && upload.documentId && (
                      <Link
                        href={`/review?document_id=${upload.documentId}`}
                        className="inline-block text-sm text-blue-600 hover:underline"
                      >
                        View extracted records →
                      </Link>
                    )}
                  </div>
                );
              })}
            </div>
          </Card>
        )}

        {/* Info */}
        <Card>
          <div className="space-y-2">
            <h3 className="font-semibold">Upload Guidelines</h3>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>✓ Maximum 5 files per upload</li>
              <li>✓ Maximum 50MB per file</li>
              <li>✓ PDF format required</li>
              <li>✓ Processing starts automatically after upload</li>
              <li>✓ View results in the Review section</li>
            </ul>
          </div>
        </Card>
      </div>
    </Layout>
  );
}
