import { format, isValid, parseISO } from "date-fns";

const parseDate = (date: string | Date | null | undefined): Date | null => {
  if (!date) return null;
  
  try {
    let parsed: Date;
    if (date instanceof Date) {
      parsed = date;
    } else if (typeof date === 'string') {
      // Try ISO format first
      parsed = parseISO(date);
    } else {
      return null;
    }
    
    return isValid(parsed) ? parsed : null;
  } catch {
    return null;
  }
};

export const formatDate = (date: string | Date | null | undefined): string => {
  const parsed = parseDate(date);
  return parsed ? format(parsed, "MMM dd, yyyy") : "—";
};

export const formatDateTime = (date: string | Date | null | undefined): string => {
  const parsed = parseDate(date);
  return parsed ? format(parsed, "MMM dd, yyyy HH:mm:ss") : "—";
};

export const formatCurrency = (amount: number): string => {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(amount);
};

export const formatPercentage = (value: number, decimals: number = 2): string => {
  return `${(value * 100).toFixed(decimals)}%`;
};

export const truncateText = (text: string, maxLength: number = 50): string => {
  return text.length > maxLength ? `${text.substring(0, maxLength)}...` : text;
};

export const capitalizeFirst = (text: string): string => {
  return text.charAt(0).toUpperCase() + text.slice(1).toLowerCase();
};
