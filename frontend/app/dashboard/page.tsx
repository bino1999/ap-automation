'use client';

import { useEffect, useState } from 'react';
import { useAuthStore } from '@store';
import { Layout, StatCard, Card } from '@components';
import { ApiClient } from '@services/api';
import { formatDate } from '@utils/formatters';
import Link from 'next/link';
import toast from 'react-hot-toast';

interface DashboardStats {
  totalDocuments: number;
  processedDocuments: number;
  totalRecords: number;
  approvedRecords: number;
  averageConfidence: number;
}

type LiveStage = 'uploaded' | 'extracting' | 'enriching' | 'ready' | 'failed' | 'cancelled';

interface LiveDocStatus {
  id: number;
  name: string;
  stage: LiveStage;
  totalRecords: number;
  errorMessage?: string;
}

const LIVE_STAGE_PERCENT: Record<LiveStage, number> = {
  uploaded: 10,
  extracting: 40,
  enriching: 75,
  ready: 100,
  failed: 100,
  cancelled: 100,
};

const LIVE_STAGE_LABEL: Record<LiveStage, string> = {
  uploaded: 'Queued for extraction…',
  extracting: 'Extracting data with AI…',
  enriching: 'Enriching records…',
  ready: 'Complete',
  failed: 'Failed',
  cancelled: 'Cancelled',
};

export default function DashboardPage() {
  const { user } = useAuthStore();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentDocuments, setRecentDocuments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState<number | null>(null);
  const [generatingTestData, setGeneratingTestData] = useState(false);
  const [clearingTestData, setClearingTestData] = useState(false);
  const [liveDoc, setLiveDoc] = useState<LiveDocStatus | null>(null);

  const handleGenerateTestData = async () => {
    try {
      setGeneratingTestData(true);
      const api = ApiClient.getInstance();
      const result = await api.generateTestData(3, 15);
      toast.success(`✅ Generated ${result.total_records} test records`);
      
      // Refresh data
      setLoading(true);
      const recentDocs = await api.getDocuments({ skip: 0, limit: 10 });
      setRecentDocuments(recentDocs ?? []);
    } catch (error) {
      toast.error('Failed to generate test data');
      console.error(error);
    } finally {
      setGeneratingTestData(false);
    }
  };

  const handleClearTestData = async () => {
    if (!confirm('Clear all test data? This cannot be undone.')) return;
    
    try {
      setClearingTestData(true);
      const api = ApiClient.getInstance();
      await api.clearTestData();
      toast.success('Test data cleared');
      setRecentDocuments([]);
      setStats(null);
    } catch (error) {
      toast.error('Failed to clear test data');
      console.error(error);
    } finally {
      setClearingTestData(false);
    }
  };

  const handleDeleteDocument = async (docId: number) => {
    if (!confirm('Are you sure you want to delete this document and all its records?')) {
      return;
    }
    
    try {
      setDeleting(docId);
      const api = ApiClient.getInstance();
      await api.deleteDocument(docId);
      setRecentDocuments(prev => prev.filter(d => d.id !== docId));
      toast.success('Document deleted successfully');
    } catch (error) {
      toast.error('Failed to delete document');
      console.error(error);
    } finally {
      setDeleting(null);
    }
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const api = ApiClient.getInstance();
        
        // Fetch documents
        const recentDocs = await api.getDocuments({ skip: 0, limit: 10 });
        setRecentDocuments(recentDocs ?? []);

        // Find the most recent in-progress doc to show as live status
        const inProgress = (recentDocs ?? []).find(
          (d: any) => ['uploaded', 'extracting', 'enriching'].includes(d.status)
        );
        if (inProgress) {
          setLiveDoc({
            id: inProgress.id,
            name: (inProgress.document_name as string | undefined) || inProgress.filename,
            stage: inProgress.status as LiveStage,
            totalRecords: inProgress.total_records ?? 0,
          });
        }

        // Calculate stats
                const allDocs = await api.getDocuments({ skip: 0, limit: 100 });
                const records = await api.getRecords({ skip: 0, limit: 100 });
        const safeDocs = allDocs ?? [];
        const safeRecords = records ?? [];

        // Exclude cancelled documents from all counts
        const activeDocs = safeDocs.filter((d: any) => d.status !== 'cancelled');
        const approved = safeRecords.filter((r: any) => r.status === 'approved').length;
        const avgConfidence = safeRecords.length > 0
          ? safeRecords.reduce((sum: number, r: any) => sum + (r.confidence || 0), 0) / safeRecords.length
          : 0;

        setStats({
          totalDocuments: activeDocs.length,
          processedDocuments: activeDocs.filter((d: any) => d.status === 'ready' || d.status === 'exported').length,
          totalRecords: safeRecords.length,
          approvedRecords: approved,
          averageConfidence: avgConfidence,
        });
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        toast.error('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // Poll live document status while it's in progress
  useEffect(() => {
    if (!liveDoc) return;
    if (['ready', 'failed', 'cancelled'].includes(liveDoc.stage)) return;

    const api = ApiClient.getInstance();
    const interval = setInterval(async () => {
      try {
        const status = await api.getDocumentStatus(liveDoc.id);
        const stage = status.status as LiveStage;
        setLiveDoc((prev) =>
          prev ? { ...prev, stage, totalRecords: status.total_records ?? prev.totalRecords, errorMessage: status.error_message } : null
        );
        if (['ready', 'failed', 'cancelled'].includes(stage)) {
          clearInterval(interval);
          if (stage === 'ready') {
            const recentDocs = await api.getDocuments({ skip: 0, limit: 10 });
            setRecentDocuments(recentDocs ?? []);
          }
        }
      } catch {
        // silently retry on next interval
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [liveDoc?.id, liveDoc?.stage]);

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Welcome, {user?.name}!</h1>
          <p className="text-gray-600 mt-2">AP Automation Dashboard</p>
        </div>

        {/* Stats Grid */}
        {!loading && stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
            <StatCard label="Total Documents" value={stats.totalDocuments} color="blue" icon="📄" />
            <StatCard label="Processed" value={stats.processedDocuments} color="green" icon="✅" />
            <StatCard label="Total Records" value={stats.totalRecords} color="blue" icon="📊" />
            <StatCard label="Approved" value={stats.approvedRecords} color="green" icon="👍" />
            <StatCard
              label="Avg Confidence"
              value={`${(stats.averageConfidence * 100).toFixed(0)}%`}
              color="yellow"
              icon="🎯"
            />
          </div>
        )}

        {/* Quick Actions */}
        <Card title="Quick Actions">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Link
              href="/upload"
              className="p-4 border rounded-lg hover:bg-blue-50 transition-colors text-center cursor-pointer"
            >
              <div className="text-3xl mb-2">📤</div>
              <div className="font-semibold">Upload Documents</div>
              <p className="text-sm text-gray-600">Add new invoices</p>
            </Link>
            <Link
              href="/review"
              className="p-4 border rounded-lg hover:bg-blue-50 transition-colors text-center cursor-pointer"
            >
              <div className="text-3xl mb-2">📋</div>
              <div className="font-semibold">Review Records</div>
              <p className="text-sm text-gray-600">Approve extracted data</p>
            </Link>
            <Link
              href="/mapping"
              className="p-4 border rounded-lg hover:bg-blue-50 transition-colors text-center cursor-pointer"
            >
              <div className="text-3xl mb-2">🔗</div>
              <div className="font-semibold">Manage Mapping</div>
              <p className="text-sm text-gray-600">Configure rules</p>
            </Link>
          </div>
        </Card>

        {/* Live Processing Status */}
        {liveDoc && (
          <Card title="Live Processing Status">
            <div className="space-y-3">
              <div className="flex items-center justify-between gap-4">
                <div className="min-w-0">
                  <p className="font-medium text-sm truncate">{liveDoc.name}</p>
                  <p className="text-xs text-gray-500 mt-0.5">{LIVE_STAGE_LABEL[liveDoc.stage]}</p>
                </div>
                {/* Stage badges */}
                <div className="flex items-center gap-1 text-xs flex-shrink-0">
                  {(['extracting', 'enriching', 'ready'] as LiveStage[]).map((s, si, arr) => {
                    const order: LiveStage[] = ['uploaded', 'extracting', 'enriching', 'ready'];
                    const currentIdx = order.indexOf(liveDoc.stage);
                    const stepIdx = order.indexOf(s);
                    const isDone = currentIdx > stepIdx || liveDoc.stage === 'ready';
                    const isActive = liveDoc.stage === s;
                    let cls = 'bg-gray-100 text-gray-400';
                    if (liveDoc.stage === 'cancelled') cls = 'bg-gray-100 text-gray-400';
                    else if (liveDoc.stage === 'failed') cls = stepIdx < currentIdx ? 'bg-green-100 text-green-700' : stepIdx === currentIdx ? 'bg-red-100 text-red-700' : 'bg-gray-100 text-gray-400';
                    else if (isDone) cls = 'bg-green-100 text-green-700';
                    else if (isActive) cls = 'bg-blue-100 text-blue-700 animate-pulse';
                    return (
                      <span key={s} className="flex items-center gap-1">
                        <span className={`px-2 py-0.5 rounded ${cls}`}>
                          {s.charAt(0).toUpperCase() + s.slice(1)}
                        </span>
                        {si < arr.length - 1 && <span className="text-gray-300">→</span>}
                      </span>
                    );
                  })}
                </div>
              </div>

              {/* Progress bar */}
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full transition-all duration-700 ${
                    liveDoc.stage === 'failed'
                      ? 'bg-red-500'
                      : liveDoc.stage === 'ready'
                      ? 'bg-green-500'
                      : liveDoc.stage === 'cancelled'
                      ? 'bg-gray-400'
                      : 'bg-blue-500'
                  }`}
                  style={{ width: `${LIVE_STAGE_PERCENT[liveDoc.stage]}%` }}
                />
              </div>

              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-500">
                  {liveDoc.stage === 'failed'
                    ? liveDoc.errorMessage ?? 'Processing failed'
                    : liveDoc.stage === 'cancelled'
                    ? 'Cancelled by user'
                    : `${LIVE_STAGE_PERCENT[liveDoc.stage]}% complete`}
                </span>
                <div className="flex items-center gap-3">
                  {liveDoc.stage === 'ready' && (
                    <span className="font-medium text-green-700">
                      {liveDoc.totalRecords} record{liveDoc.totalRecords !== 1 ? 's' : ''} extracted
                    </span>
                  )}
                  {liveDoc.stage === 'ready' && (
                    <Link
                      href={`/review?document=${liveDoc.id}`}
                      className="text-blue-600 hover:underline text-xs"
                    >
                      Review →
                    </Link>
                  )}
                  {!['ready', 'failed', 'cancelled'].includes(liveDoc.stage) && (
                    <button
                      onClick={async () => {
                        // Cancel backend processing (kills the Gemini task)
                        try {
                          const api = ApiClient.getInstance();
                          await api.cancelDocument(liveDoc.id);
                          // Delete the document record so it doesn't count in stats
                          await api.deleteDocument(liveDoc.id);
                          setRecentDocuments((prev) => prev.filter((d: any) => d.id !== liveDoc.id));
                          // Recalculate stats: decrement total and processed counts
                          setStats((prev) =>
                            prev
                              ? {
                                  ...prev,
                                  totalDocuments: Math.max(0, prev.totalDocuments - 1),
                                }
                              : prev
                          );
                        } catch {
                          // ignore — status is already cancelled in DB
                        }
                        setLiveDoc(null);
                      }}
                      className="text-xs text-gray-400 hover:text-red-600"
                    >
                      Dismiss
                    </button>
                  )}
                  {['ready', 'failed', 'cancelled'].includes(liveDoc.stage) && (
                    <button
                      onClick={() => setLiveDoc(null)}
                      className="text-xs text-gray-400 hover:text-gray-600"
                    >
                      ✕
                    </button>
                  )}
                </div>
              </div>
            </div>
          </Card>
        )}

        {/* Recent Documents */}
        <Card title="Recent Uploads">
          <div className="space-y-3">
            {recentDocuments.length === 0 ? (
              <p className="text-gray-500 text-center py-8">No documents yet</p>
            ) : (
              recentDocuments.map((doc: any) => (
                <div
                  key={doc.id}
                  className="flex items-center justify-between p-3 border rounded-lg hover:bg-gray-50"
                >
                  <Link
                    href={`/review?document=${doc.id}`}
                    className="flex-1 flex items-center justify-between cursor-pointer min-w-0 gap-4"
                  >
                    {/* Document name + meta */}
                    <div className="flex-1 min-w-0">
                      <p className="font-medium truncate">
                        {doc.document_name || doc.filename}
                      </p>
                      <p className="text-xs text-gray-500 mt-0.5">
                        {doc.filename}
                      </p>
                      <p className="text-xs text-gray-400 mt-0.5">
                        {formatDate(doc.upload_date || doc.created_at)}
                        {doc.uploaded_by_name ? ` · Uploaded by ${doc.uploaded_by_name}` : ''}
                      </p>
                    </div>

                    {/* Records + status */}
                    <div className="flex items-center gap-3 flex-shrink-0">
                      <span className="text-sm font-medium text-gray-700">
                        {doc.total_records ?? 0} record{doc.total_records === 1 ? '' : 's'}
                      </span>
                      {(() => {
                        const statusColors: Record<string, string> = {
                          ready: 'bg-green-100 text-green-700',
                          failed: 'bg-red-100 text-red-700',
                          extracting: 'bg-yellow-100 text-yellow-700',
                          enriching: 'bg-yellow-100 text-yellow-700',
                        };
                        const cls = statusColors[doc.status] ?? 'bg-blue-100 text-blue-700';
                        return (
                          <span className={`text-xs font-medium px-2.5 py-1 rounded-full ${cls}`}>
                            {doc.status}
                          </span>
                        );
                      })()}
                    </div>
                  </Link>
                  <button
                    onClick={(e) => {
                      e.preventDefault();
                      handleDeleteDocument(doc.id);
                    }}
                    disabled={deleting === doc.id}
                    className="ml-4 px-3 py-1 bg-red-50 text-red-600 hover:bg-red-100 rounded text-sm disabled:opacity-50 flex-shrink-0"
                  >
                    {deleting === doc.id ? 'Deleting...' : 'Delete'}
                  </button>
                </div>
              ))
            )}
          </div>
        </Card>

        {/* Development Section */}
        <Card title="🧪 Development & Testing">
          <div className="space-y-4">
            <p className="text-sm text-gray-600">
              Use these tools to test the application with sample data. Useful for diagnosing extraction issues.
            </p>
            <div className="flex gap-3 flex-wrap">
              <button
                onClick={handleGenerateTestData}
                disabled={generatingTestData}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 text-sm font-medium"
              >
                {generatingTestData ? '⏳ Generating...' : '✨ Generate Test Data'}
              </button>
              <button
                onClick={handleClearTestData}
                disabled={clearingTestData}
                className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:opacity-50 text-sm font-medium"
              >
                {clearingTestData ? '⏳ Clearing...' : '🗑️ Clear All Data'}
              </button>
            </div>
            <div className="p-3 bg-amber-50 border border-amber-200 rounded-lg text-sm text-amber-800">
              <p className="font-medium">ℹ️ Test Data Creator</p>
              <p className="mt-1">Generates 3 documents with 15 records each to verify the display functionality is working correctly.</p>
            </div>
          </div>
        </Card>
      </div>
    </Layout>
  );
}
