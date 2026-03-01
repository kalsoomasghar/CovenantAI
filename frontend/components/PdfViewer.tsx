'use client';

import { useState, useEffect } from 'react';
import { Document, Page, pdfjs } from 'react-pdf';
import 'react-pdf/dist/Page/AnnotationLayer.css';
import 'react-pdf/dist/Page/TextLayer.css';

pdfjs.GlobalWorkerOptions.workerSrc = `//unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;

type Props = {
  documentId: string;
  pageNumber: number;
  onPageChange?: (page: number) => void;
  highlightPage?: number;
  pdfUrl?: string | null;
};

export function PdfViewer({ documentId, pageNumber, onPageChange, highlightPage, pdfUrl }: Props) {
  const [numPages, setNumPages] = useState<number | null>(null);
  const [url, setUrl] = useState<string | null>(pdfUrl || null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (pdfUrl) {
      setUrl(pdfUrl);
      setLoading(false);
      return;
    }
    let objectUrl: string | null = null;
    async function load() {
      try {
        const { api } = await import('@/lib/api');
        const blob = await api.getPdfBlob(`/documents/${documentId}/file`);
        objectUrl = URL.createObjectURL(blob);
        setUrl(objectUrl);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to load PDF');
        setUrl('/sample-credit-agreement.pdf'); // fallback to public sample if any
      } finally {
        setLoading(false);
      }
    }
    load();
    return () => {
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [documentId, pdfUrl]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full min-h-[400px] bg-slate-100 rounded-lg">
        <div className="text-slate-500">Loading PDF…</div>
      </div>
    );
  }
  if (error && !url) {
    return (
      <div className="flex items-center justify-center h-full min-h-[400px] bg-slate-100 rounded-lg text-red-600">
        {error}. Upload a document to view it here.
      </div>
    );
  }
  if (!url) return null;

  return (
    <div className="overflow-auto max-h-[calc(100vh-12rem)]">
      <Document
        file={url}
        onLoadSuccess={({ numPages }) => setNumPages(numPages)}
        loading={<div className="p-8 text-slate-500">Loading…</div>}
      >
        <Page
          pageNumber={pageNumber}
          renderTextLayer={true}
          renderAnnotationLayer={true}
          className={highlightPage === pageNumber ? 'ring-2 ring-sky-500 rounded' : ''}
        />
      </Document>
      {numPages !== null && (
        <div className="flex items-center gap-2 mt-4 pb-4">
          <button
            type="button"
            onClick={() => onPageChange?.(Math.max(1, pageNumber - 1))}
            disabled={pageNumber <= 1}
            className="px-3 py-1 rounded border border-slate-300 disabled:opacity-50 text-sm"
          >
            Previous
          </button>
          <span className="text-sm text-slate-600">
            Page {pageNumber} of {numPages}
          </span>
          <button
            type="button"
            onClick={() => onPageChange?.(Math.min(numPages, pageNumber + 1))}
            disabled={pageNumber >= numPages}
            className="px-3 py-1 rounded border border-slate-300 disabled:opacity-50 text-sm"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
