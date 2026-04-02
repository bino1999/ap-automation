import React, { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import clsx from "clsx";

interface UploadZoneProps {
  onFilesSelected: (files: File[]) => void;
  maxFiles?: number;
  maxFileSize?: number;
  accept?: Record<string, string[]>;
  disabled?: boolean;
}

export const UploadZone: React.FC<UploadZoneProps> = ({
  onFilesSelected,
  maxFiles = 10,
  maxFileSize = 50 * 1024 * 1024, // 50MB
  accept = { "application/pdf": [".pdf"] },
  disabled = false,
}) => {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      onFilesSelected(acceptedFiles);
    },
    [onFilesSelected]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept,
    maxFiles,
    maxSize: maxFileSize,
    disabled,
  });

  return (
    <div
      {...getRootProps()}
      className={clsx(
        "border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors",
        isDragActive
          ? "border-blue-500 bg-blue-50"
          : "border-gray-300 bg-gray-50 hover:border-gray-400",
        disabled && "opacity-50 cursor-not-allowed"
      )}
    >
      <input {...getInputProps()} />
      {isDragActive ? (
        <div>
          <p className="text-lg font-semibold text-blue-600">Drop the PDF files here...</p>
        </div>
      ) : (
        <div>
          <p className="text-lg font-semibold text-gray-700">Drag & drop PDF files here</p>
          <p className="text-sm text-gray-500 mt-2">or click to select files</p>
          <p className="text-xs text-gray-400 mt-2">
            Maximum {maxFiles} files, {(maxFileSize / 1024 / 1024).toFixed(0)}MB each
          </p>
        </div>
      )}
    </div>
  );
};
