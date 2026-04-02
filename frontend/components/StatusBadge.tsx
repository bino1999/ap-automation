import React from "react";
import { DocumentStatus, RecordStatus } from "@/types";
import clsx from "clsx";

interface StatusBadgeProps {
  status: DocumentStatus | RecordStatus;
  size?: "sm" | "md";
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, size = "md" }) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case "uploaded":
      case "extracting":
      case "enriching":
        return "bg-blue-100 text-blue-800";
      case "ready":
      case "enriched":
        return "bg-yellow-100 text-yellow-800";
      case "approved":
        return "bg-green-100 text-green-800";
      case "under_review":
        return "bg-purple-100 text-purple-800";
      case "rejected":
      case "failed":
        return "bg-red-100 text-red-800";
      case "exported":
        return "bg-indigo-100 text-indigo-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  const sizeClasses = size === "sm" ? "px-2 py-1 text-xs" : "px-3 py-1 text-sm";

  return (
    <span className={clsx("font-medium rounded-full", getStatusColor(status), sizeClasses)}>
      {status.replace(/_/g, " ").charAt(0).toUpperCase() + status.replace(/_/g, " ").slice(1)}
    </span>
  );
};
