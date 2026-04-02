'use client';

import { useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import { Layout, DataTable, Card, Button } from '@components';
import { ApiClient } from '@services/api';
import { useRecordsStore } from '@store';
import { formatCurrency } from '@utils/formatters';
import toast from 'react-hot-toast';

export default function ReviewPage() {
  const searchParams = useSearchParams();
  const documentId = searchParams.get('document');
  const { records, setRecords, selectedRecords, setSelectedRecords } = useRecordsStore();
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [filters, setFilters] = useState({
    status: '',
    minConfidence: 0,
    page: 1,
    pageSize: 20,
  });

  useEffect(() => {
    const fetchRecords = async () => {
      try {
        const api = ApiClient.getInstance();
        const baseParams: any = {};
        if (documentId) baseParams.document_id = parseInt(documentId);
        if (filters.status) baseParams.status = filters.status;
        if (filters.minConfidence > 0) baseParams.confidence_min = filters.minConfidence;

        const [fetchedRecords, fetchedTotal] = await Promise.all([
          api.getRecords({
            ...baseParams,
            skip: (filters.page - 1) * filters.pageSize,
            limit: filters.pageSize,
          }),
          api.getRecordsCount(baseParams),
        ]);

        setRecords(fetchedRecords ?? []);
        setTotal(fetchedTotal);
      } catch (error) {
        toast.error('Failed to load records');
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    fetchRecords();
  }, [filters, documentId, setRecords]);

  const handleEditRecord = async (row: any, field: string, value: any) => {
    try {
      const api = ApiClient.getInstance();
      await api.updateRecord(row.id, { [field]: value });
      toast.success('Record updated');

      // Update local state
      setRecords(records.map((r: any) => r.id === row.id ? { ...r, [field]: value } : r));
    } catch (error) {
      toast.error('Failed to update record');
      console.error(error);
    }
  };

  const handleDeleteRecord = async (row: any) => {
    if (!confirm(`Delete record #${row.id} (${row.invoice_number})?`)) return;
    try {
      const api = ApiClient.getInstance();
      await api.deleteRecord(row.id);
      toast.success('Record deleted');
      setRecords(records.filter((r: any) => r.id !== row.id));
    } catch (error) {
      toast.error('Failed to delete record');
      console.error(error);
    }
  };

  // Map row indices from DataTable back to actual record IDs
  const handleSelectionChange = (indices: number[]) => {
    const ids = indices.map((i) => records[i]?.id).filter(Boolean) as number[];
    setSelectedRecords(ids);
  };

  const handleApproveSelected = async () => {
    if (selectedRecords.length === 0) {
      toast.error('No records selected');
      return;
    }

    try {
      const api = ApiClient.getInstance();
      await Promise.all(selectedRecords.map((id) => api.approveRecord(id)));
      toast.success(`${selectedRecords.length} records approved!`);
      setSelectedRecords([]);
      
      // Refresh records
      const baseParams: any = {};
      if (documentId) baseParams.document_id = parseInt(documentId);
      if (filters.status) baseParams.status = filters.status;

      const [fresh, freshTotal] = await Promise.all([
        api.getRecords({
          ...baseParams,
          skip: (filters.page - 1) * filters.pageSize,
          limit: filters.pageSize,
        }),
        api.getRecordsCount(baseParams),
      ]);
      setRecords(fresh ?? []);
      setTotal(freshTotal);
    } catch (error) {
      toast.error('Failed to approve records');
      console.error(error);
    }
  };

  const handleDeleteSelected = async () => {
    if (selectedRecords.length === 0) {
      toast.error('No records selected');
      return;
    }
    if (!confirm(`Delete ${selectedRecords.length} selected record(s)? This cannot be undone.`)) return;

    try {
      const api = ApiClient.getInstance();
      await api.deleteRecords(selectedRecords);
      toast.success(`${selectedRecords.length} records deleted`);
      setSelectedRecords([]);
      setRecords(records.filter((r: any) => !selectedRecords.includes(r.id)));
    } catch (error) {
      toast.error('Failed to delete records');
      console.error(error);
    }
  };

  const handleExport = async () => {
    try {
      const api = ApiClient.getInstance();
      const blob = await api.exportRecords('csv');
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `records-${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success('Export started!');
    } catch (error) {
      toast.error('Failed to export records');
      console.error(error);
    }
  };

  const columns = [
    {
      key: 'company_name',
      label: 'Company',
      sortable: true,
    },
    {
      key: 'outlet_code',
      label: 'Outlet',
      sortable: true,
    },
    {
      key: 'vendor_name',
      label: 'Vendor',
      sortable: true,
      editable: true,
    },
    {
      key: 'vendor_code',
      label: 'Vendor Code',
      sortable: true,
      editable: true,
    },
    {
      key: 'document_category',
      label: 'Category',
      sortable: true,
    },
    {
      key: 'document_type',
      label: 'Doc Type',
      sortable: true,
    },
    {
      key: 'invoice_number',
      label: 'Invoice No.',
      sortable: true,
    },
    {
      key: 'cn_number',
      label: 'CN No.',
      render: (value: string) => value ?? '—',
    },
    {
      key: 'date',
      label: 'Date',
      render: (value: string) => value ?? '—',
    },
    {
      key: 'debit',
      label: 'Debit',
      render: (value: number) => (value !== null && value !== undefined) ? formatCurrency(value) : '—',
    },
    {
      key: 'credit',
      label: 'Credit',
      render: (value: number) => (value !== null && value !== undefined) ? formatCurrency(value) : '—',
    },
    {
      key: 'account_code',
      label: 'Account Code',
      sortable: true,
      editable: true,
    },
    {
      key: 'account_description',
      label: 'Account Desc.',
      editable: true,
      render: (value: string) => value || '—',
    },
    {
      key: 'document_description',
      label: 'Description',
      render: (value: string) => value ?? '—',
    },
    {
      key: 'confidence',
      label: 'Confidence',
      render: (value: number) => {
        let barColor = 'bg-red-500';
        if (value >= 0.8) barColor = 'bg-green-500';
        else if (value >= 0.6) barColor = 'bg-yellow-500';
        return (
          <div className="flex items-center gap-2">
            <div className="w-20 bg-gray-200 rounded-full h-2">
              <div
                className={`h-2 rounded-full ${barColor}`}
                style={{ width: `${value * 100}%` }}
              />
            </div>
            <span className="text-sm font-medium">{(value * 100).toFixed(0)}%</span>
          </div>
        );
      },
    },
    {
      key: 'extraction_remarks',
      label: 'Remarks',
      render: (value: string) => value ?? '—',
    },
    {
      key: 'status',
      label: 'Status',
      render: (value: string) => {
        const statusColors: Record<string, string> = {
          APPROVED: 'bg-green-100 text-green-800',
          REJECTED: 'bg-red-100 text-red-800',
          ENRICHED: 'bg-blue-100 text-blue-800',
          UNDER_REVIEW: 'bg-purple-100 text-purple-800',
          EXTRACTED: 'bg-yellow-100 text-yellow-800',
        };
        const colorClass = statusColors[value] ?? 'bg-yellow-100 text-yellow-800';
        return (
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${colorClass}`}>
            {value}
          </span>
        );
      },
    },
    {
      key: 'actions',
      label: 'Actions',
      render: (_: any, row: any) => (
        <button
          onClick={(e) => { e.stopPropagation(); handleDeleteRecord(row); }}
          className="px-2 py-1 text-xs text-white bg-red-500 hover:bg-red-600 rounded"
          title="Delete record"
        >
          Delete
        </button>
      ),
    },
  ];

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Review Records</h1>
          <p className="text-gray-600 mt-2">Review and approve extracted records</p>
        </div>

        {/* Filters and Actions */}
        <Card>
          <div className="flex gap-4 items-end flex-wrap">
            <div className="flex-1 min-w-[200px]">
              <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
              <select
                value={filters.status}
                onChange={(e) => setFilters({ ...filters, status: e.target.value, page: 1 })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                <option value="">All Statuses</option>
                <option value="EXTRACTED">Extracted</option>
                <option value="ENRICHED">Enriched</option>
                <option value="UNDER_REVIEW">Under Review</option>
                <option value="APPROVED">Approved</option>
                <option value="REJECTED">Rejected</option>
              </select>
            </div>

            <div className="flex-1 min-w-[200px]">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Minimum Confidence
              </label>
              <input
                type="range"
                min="0"
                max="100"
                value={filters.minConfidence * 100}
                onChange={(e) =>
                  setFilters({ ...filters, minConfidence: parseInt(e.target.value) / 100, page: 1 })
                }
                className="w-full"
              />
              <span className="text-sm text-gray-500">{(filters.minConfidence * 100).toFixed(0)}%</span>
            </div>

            <div className="flex gap-2">
              {selectedRecords.length > 0 && (
                <>
                  <Button variant="success" onClick={handleApproveSelected}>
                    Approve Selected ({selectedRecords.length})
                  </Button>
                  <Button variant="danger" onClick={handleDeleteSelected}>
                    Delete Selected ({selectedRecords.length})
                  </Button>
                </>
              )}
              <Button variant="secondary" onClick={handleExport}>
                📥 Export
              </Button>
            </div>
          </div>
        </Card>

        {/* Data Table */}
        <DataTable
          columns={columns}
          data={records}
          selectable
          onSelectionChange={handleSelectionChange}
          onEdit={handleEditRecord}
          loading={loading}
          pagination={{
            page: filters.page,
            pageSize: filters.pageSize,
            total,
            onPageChange: (page) => setFilters((prev) => ({ ...prev, page })),
          }}
        />
      </div>
    </Layout>
  );
}
