const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('covenantai_token');
}

function getHeaders(includeAuth = true): HeadersInit {
  const headers: HeadersInit = { 'Content-Type': 'application/json' };
  const token = getToken();
  if (includeAuth && token) headers['Authorization'] = `Bearer ${token}`;
  return headers;
}

export const api = {
  async get<T>(path: string): Promise<T> {
    const res = await fetch(`${API_BASE}${path}`, { headers: getHeaders() });
    if (!res.ok) throw new Error(await res.text().catch(() => res.statusText));
    return res.json();
  },
  async post<T>(path: string, body?: unknown): Promise<T> {
    const res = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers: getHeaders(),
      body: body ? JSON.stringify(body) : undefined,
    });
    if (!res.ok) throw new Error(await res.text().catch(() => res.statusText));
    return res.json();
  },
  async patch<T>(path: string, body: unknown): Promise<T> {
    const res = await fetch(`${API_BASE}${path}`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(await res.text().catch(() => res.statusText));
    return res.json();
  },
  async upload(path: string, file: File, entityName?: string): Promise<unknown> {
    const form = new FormData();
    form.append('file', file);
    if (entityName) form.append('entity_name', entityName);
    const token = getToken();
    const headers: HeadersInit = {};
    if (token) headers['Authorization'] = `Bearer ${token}`;
    const res = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers,
      body: form,
    });
    if (!res.ok) throw new Error(await res.text().catch(() => res.statusText));
    return res.json();
  },
  async getPdfBlob(path: string): Promise<Blob> {
    const token = getToken();
    const base = API_BASE.replace('/api', '');
    const url = path.startsWith('http') ? path : `${base}${path}`;
    const res = await fetch(url, { headers: token ? { Authorization: `Bearer ${token}` } : {} });
    if (!res.ok) throw new Error('Failed to load PDF');
    return res.blob();
  },
  async getBlob(path: string): Promise<Blob> {
    const token = getToken();
    const base = API_BASE.replace('/api', '');
    const url = path.startsWith('/') ? `${base}${path}` : `${base}/api/${path.replace(/^api\//, '')}`;
    const res = await fetch(url, { headers: token ? { Authorization: `Bearer ${token}` } : {} });
    if (!res.ok) throw new Error(await res.text().catch(() => 'Download failed'));
    return res.blob();
  },
};

export type User = { id: string; email: string; full_name?: string; role: string };
export type TokenResponse = { access_token: string; token_type: string; user: User };
export type DocumentItem = {
  id: string;
  filename: string;
  file_path: string;
  file_size_bytes?: number;
  entity_name?: string;
  status: string;
  page_count?: number;
  uploader_id?: string;
  created_at: string;
  updated_at: string;
};
export type ExtractedClauseItem = {
  id: string;
  document_id: string;
  clause_type: string;
  extracted_value: string;
  original_paragraph?: string;
  page_number: number;
  bbox_x?: number;
  bbox_y?: number;
  bbox_width?: number;
  bbox_height?: number;
  confidence_score: number;
  validation_status?: string;
  validation_message?: string;
  reviewed_at?: string;
  edited_value?: string;
  created_at: string;
};
export type StructuredData = {
  document_id: string;
  clauses: Array<{
    id: string;
    clause_type: string;
    extracted_value: string;
    page_number: number;
    confidence_score: number;
    validation_status?: string;
    bbox?: { x: number; y: number; width: number; height: number };
  }>;
  financial_metrics: Array<{
    id: string;
    metric_name: string;
    extracted_value?: string;
    numeric_value?: number;
    unit?: string;
    validation_passed?: string;
  }>;
};
