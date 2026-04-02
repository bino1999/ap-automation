import React from "react";
import clsx from "clsx";

interface CardProps {
  children: React.ReactNode;
  title?: string;
  className?: string;
  padding?: "sm" | "md" | "lg";
}

export const Card: React.FC<CardProps> = ({ children, title, className, padding = "md" }) => {
  const paddingClasses = {
    sm: "p-4",
    md: "p-6",
    lg: "p-8",
  };

  return (
    <div className={clsx("bg-white rounded-lg shadow-md border border-gray-200", className)}>
      {title && <div className="px-6 py-4 border-b font-semibold text-lg">{title}</div>}
      <div className={paddingClasses[padding]}>{children}</div>
    </div>
  );
};

interface StatCardProps {
  label: string;
  value: string | number;
  icon?: React.ReactNode;
  color?: "blue" | "green" | "yellow" | "red";
}

export const StatCard: React.FC<StatCardProps> = ({ label, value, icon, color = "blue" }) => {
  const colorClasses = {
    blue: "bg-blue-50 text-blue-600 border-blue-200",
    green: "bg-green-50 text-green-600 border-green-200",
    yellow: "bg-yellow-50 text-yellow-600 border-yellow-200",
    red: "bg-red-50 text-red-600 border-red-200",
  };

  return (
    <Card className={clsx("border", colorClasses[color])}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-gray-600 text-sm font-medium">{label}</p>
          <p className="text-3xl font-bold mt-2">{value}</p>
        </div>
        {icon && <div className="text-3xl opacity-50">{icon}</div>}
      </div>
    </Card>
  );
};
