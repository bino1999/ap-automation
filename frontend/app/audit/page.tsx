'use client';

import { useEffect, useState } from 'react';
import { Layout, DataTable, Card } from '@components';
import { ApiClient } from '@services/api';
import { AuditLog } from '@/types';
import { formatDate, formatDateTime } from '@utils/formatters';
import toast from 'react-hot-toast';

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    action: '',
    page: 1,
    pageSize: 20,
  });

  useEffect(() => {
    fetchLogs();
  }, [filters]);

  const fetchLogs = async () => {
    try {
      const api = ApiClient.getInstance();
      setLoading(true);

      const params: any = {
        skip: (filters.page - 1) * filters.pageSize,
        limit: filters.pageSize,
      };

      if (filters.action) params.action = filters.action;

      const logs = await api.getAuditLogs(params);
      setLogs(logs ?? []);
    } catch (error) {
      toast.error('Failed to load audit logs');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    {
      key: 'action',
      label: 'Action',
      render: (value: string) => (
        <span className={`px-3 py-1 rounded-full text-sm font-medium ${
          value === 'created' ? 'bg-green-100 text-green-800' :
          value === 'updated' ? 'bg-blue-100 text-blue-800' :
          value === 'deleted' ? 'bg-red-100 text-red-800' :
          'bg-gray-100 text-gray-800'
        }`}>
          {value}
        </span>
      ),
    },
    {
      key: 'document_id',
      label: 'Document ID',
      render: (value: number) => value ? `DOC-${value}` : '—',
    },
    {
      key: 'record_id',
      label: 'Record ID',
      render: (value: number) => value ? `REC-${value}` : '—',
    },
    {
      key: 'user_id',
      label: 'User ID',
    },
    {
      key: 'timestamp',
      label: 'Timestamp',
      render: (value: string) => formatDateTime(value),
    },
    {
      key: 'new_value',
      label: 'Changes',
      render: (value: string) => (
        <button
          onClick={() => {
            if (value) {
              toast.success('Copied to clipboard');
              navigator.clipboard.writeText(value);
            }
          }}
          className="text-blue-600 hover:text-blue-800 text-sm"
        >
          {value ? 'View' : '—'}
        </button>
      ),
    },
  ];

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Audit Log</h1>
          <p className="text-gray-600 mt-2">System activity and change history</p>
        </div>

        {/* Filters */}
        <Card>
          <div className="flex gap-4 items-end flex-wrap">
            <div className="flex-1 min-w-[200px]">
              <label className="block text-sm font-medium text-gray-700 mb-1">Action</label>
              <select
                value={filters.action}
                onChange={(e) => setFilters({ ...filters, action: e.target.value, page: 1 })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                <option value="">All Actions</option>
                <option value="created">Created</option>
                <option value="updated">Updated</option>
                <option value="deleted">Deleted</option>
              </select>
            </div>
          </div>
        </Card>

        {/* Audit Table */}
        <DataTable
          columns={columns}
          data={logs}
          loading={loading}
        />
      </div>
    </Layout>
  );
}
