import React, { useState } from "react";
import clsx from "clsx";
import { Button } from "./Button";

interface Column {
  key: string;
  label: string;
  sortable?: boolean;
  render?: (value: any, row: any) => React.ReactNode;
  className?: string;
  editable?: boolean;
}

interface DataTableProps {
  columns: Column[];
  data: any[];
  onRowClick?: (row: any) => void;
  onEdit?: (row: any, field: string, value: any) => void;
  selectable?: boolean;
  onSelectionChange?: (selectedIds: number[]) => void;
  loading?: boolean;
  pagination?: {
    page: number;
    pageSize: number;
    total: number;
    onPageChange: (page: number) => void;
  };
}

export const DataTable: React.FC<DataTableProps> = ({
  columns,
  data,
  onRowClick,
  onEdit,
  selectable = false,
  onSelectionChange,
  loading = false,
  pagination,
}) => {
  const [selectedRows, setSelectedRows] = useState<Set<number>>(new Set());
  const [editingCell, setEditingCell] = useState<{ rowIdx: number; colKey: string } | null>(null);
  const [editValue, setEditValue] = useState("");

  const handleSelectAll = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newSelected = new Set<number>();
    if (e.target.checked) {
      data.forEach((row, idx) => {
        newSelected.add(idx);
      });
    }
    setSelectedRows(newSelected);
    onSelectionChange?.(Array.from(newSelected));
  };

  const handleSelectRow = (idx: number) => {
    const newSelected = new Set(selectedRows);
    if (newSelected.has(idx)) {
      newSelected.delete(idx);
    } else {
      newSelected.add(idx);
    }
    setSelectedRows(newSelected);
    onSelectionChange?.(Array.from(newSelected));
  };

  const handleEditStart = (rowIdx: number, colKey: string, currentValue: any) => {
    setEditingCell({ rowIdx, colKey });
    setEditValue(currentValue ?? "");
  };

  const handleEditSave = (row: any, colKey: string) => {
    onEdit?.(row, colKey, editValue);
    setEditingCell(null);
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin text-blue-600 text-2xl">⏳</div>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto border rounded-lg">
      <table className="w-full">
        <thead className="bg-gray-100 border-b">
          <tr>
            {selectable && (
              <th className="px-4 py-2 text-left w-10">
                <input
                  type="checkbox"
                  checked={selectedRows.size === data.length && data.length > 0}
                  onChange={handleSelectAll}
                  className="rounded"
                />
              </th>
            )}
            {columns.map((col) => (
              <th
                key={col.key}
                className={clsx(
                  "px-4 py-2 text-left font-semibold text-sm text-gray-700",
                  col.sortable && "cursor-pointer hover:bg-gray-200"
                )}
              >
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.length === 0 ? (
            <tr>
              <td colSpan={columns.length + (selectable ? 1 : 0)} className="px-4 py-8 text-center text-gray-500">
                No records found
              </td>
            </tr>
          ) : (
            data.map((row, rowIdx) => (
              <tr
                key={rowIdx}
                className={clsx(
                  "border-b hover:bg-gray-50 cursor-pointer",
                  selectedRows.has(rowIdx) && "bg-blue-50"
                )}
                onClick={() => onRowClick?.(row)}
              >
                {selectable && (
                  <td className="px-4 py-2" onClick={(e) => e.stopPropagation()}>
                    <input
                      type="checkbox"
                      checked={selectedRows.has(rowIdx)}
                      onChange={() => handleSelectRow(rowIdx)}
                      className="rounded"
                    />
                  </td>
                )}
                {columns.map((col) => (
                  <td key={`${rowIdx}-${col.key}`} className={clsx("px-4 py-2 text-sm", col.className)}>
                    {editingCell?.rowIdx === rowIdx && editingCell?.colKey === col.key && col.editable ? (
                      <div className="flex gap-2" onClick={(e) => e.stopPropagation()}>
                        <input
                          type="text"
                          value={editValue}
                          onChange={(e) => setEditValue(e.target.value)}
                          className="px-2 py-1 border rounded text-sm flex-1"
                          autoFocus
                        />
                        <Button size="sm" variant="primary" onClick={() => handleEditSave(row, col.key)}>
                          Save
                        </Button>
                      </div>
                    ) : col.editable ? (
                      <div
                        className="hover:bg-yellow-100 px-2 py-1 rounded cursor-pointer"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleEditStart(rowIdx, col.key, row[col.key]);
                        }}
                      >
                        {col.render ? col.render(row[col.key], row) : String(row[col.key] ?? "-")}
                      </div>
                    ) : col.render ? (
                      col.render(row[col.key], row)
                    ) : (
                      String(row[col.key] ?? "-")
                    )}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>

      {pagination && (
        <div className="px-4 py-3 bg-gray-50 border-t flex items-center justify-between">
          <span className="text-sm text-gray-600">
            Showing {pagination.pageSize * (pagination.page - 1) + 1} to{" "}
            {Math.min(pagination.pageSize * pagination.page, pagination.total)} of {pagination.total}
          </span>
          <div className="flex gap-2">
            <Button
              size="sm"
              variant="secondary"
              onClick={() => pagination.onPageChange(Math.max(1, pagination.page - 1))}
              disabled={pagination.page === 1}
            >
              Previous
            </Button>
            <span className="px-3 py-2 text-sm">Page {pagination.page}</span>
            <Button
              size="sm"
              variant="secondary"
              onClick={() => pagination.onPageChange(pagination.page + 1)}
              disabled={pagination.pageSize * pagination.page >= pagination.total}
            >
              Next
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};
