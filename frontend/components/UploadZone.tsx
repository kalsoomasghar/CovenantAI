'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { FileUp } from 'lucide-react';

type Props = {
  onUpload: (files: File[], entityName?: string) => Promise<void>;
  uploading: boolean;
};

export function UploadZone({ onUpload, uploading }: Props) {
  const [entityName, setEntityName] = useState('');
  const onDrop = useCallback(
    (accepted: File[]) => {
      const pdfs = accepted.filter((f) => f.name.toLowerCase().endsWith('.pdf'));
      if (pdfs.length) onUpload(pdfs, entityName || undefined);
    },
    [onUpload, entityName]
  );
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    disabled: uploading,
    multiple: true,
  });

  return (
    <div className="space-y-3">
      <div className="flex gap-4 items-center flex-wrap">
        <input
          type="text"
          placeholder="Entity name (optional)"
          value={entityName}
          onChange={(e) => setEntityName(e.target.value)}
          className="px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-sky-500 focus:border-sky-500 w-64"
        />
      </div>
      <div
        {...getRootProps()}
        className={`
          border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition
          ${isDragActive ? 'border-sky-500 bg-sky-50' : 'border-slate-300 bg-white hover:border-slate-400'}
          ${uploading ? 'opacity-60 pointer-events-none' : ''}
        `}
      >
        <input {...getInputProps()} />
        <FileUp className="mx-auto h-12 w-12 text-slate-400 mb-3" />
        <p className="text-slate-600 font-medium">
          {uploading ? 'Uploading…' : isDragActive ? 'Drop PDFs here' : 'Drag and drop PDFs here, or click to select'}
        </p>
        <p className="text-slate-500 text-sm mt-1">Credit agreements and SME financial statements</p>
      </div>
    </div>
  );
}
