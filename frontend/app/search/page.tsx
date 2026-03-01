'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { useQuery } from '@tanstack/react-query';
import { Layout } from '@/components/Layout';
import { api } from '@/lib/api';
import { Search as SearchIcon } from 'lucide-react';
import Link from 'next/link';

type SearchResultItem = {
  document_id: string;
  document_name: string;
  clause_type?: string;
  snippet: string;
  page_number?: number;
  score?: number;
};

export default function SearchPage() {
  const { token, isLoading } = useAuth();
  const router = useRouter();
  const [query, setQuery] = useState('');
  const [submitted, setSubmitted] = useState('');

  useEffect(() => {
    if (!isLoading && !token) router.push('/login');
  }, [token, isLoading, router]);

  const { data, isLoading: searchLoading } = useQuery({
    queryKey: ['search', submitted],
    queryFn: () => api.post<{ query: string; results: SearchResultItem[] }>('/search', { query: submitted, limit: 20 }),
    enabled: !!token && submitted.length > 0,
  });

  const results = data?.results ?? [];

  if (!token) return null;

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-semibold text-slate-900">Portfolio search</h1>
        <p className="text-slate-600 mt-1">Natural language search across documents (e.g. “EBITDA definition including add-backs”, “lien restrictions on subsidiaries”).</p>
      </div>

      <form
        className="flex gap-2 max-w-2xl mb-8"
        onSubmit={(e) => { e.preventDefault(); setSubmitted(query.trim()); }}
      >
        <div className="flex-1 relative">
          <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder='e.g. "loans with EBITDA definition including add-backs"'
            className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-slate-300 focus:ring-2 focus:ring-sky-500 focus:border-sky-500"
          />
        </div>
        <button
          type="submit"
          className="px-4 py-2.5 rounded-lg bg-sky-600 text-white font-medium hover:bg-sky-700"
        >
          Search
        </button>
      </form>

      {searchLoading && submitted && (
        <div className="text-slate-500 py-4">Searching…</div>
      )}
      {!searchLoading && submitted && (
        <div className="space-y-4">
          <p className="text-sm text-slate-600">
            {results.length} result{results.length !== 1 ? 's' : ''} for “{submitted}”
          </p>
          {results.length === 0 ? (
            <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-slate-500">
              No matching clauses. Try different keywords or upload more documents.
            </div>
          ) : (
            <div className="space-y-3">
              {results.map((r, i) => (
                <Link
                  key={`${r.document_id}-${i}`}
                  href={`/dashboard/${r.document_id}`}
                  className="block bg-white rounded-xl border border-slate-200 p-4 hover:border-sky-300 hover:shadow-sm transition"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-medium text-slate-900">{r.document_name}</span>
                    {r.clause_type && (
                      <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-600">{r.clause_type}</span>
                    )}
                  </div>
                  <p className="text-sm text-slate-600 mt-1 line-clamp-2">{r.snippet}</p>
                  {r.page_number != null && (
                    <p className="text-xs text-slate-400 mt-1">Page {r.page_number}</p>
                  )}
                </Link>
              ))}
            </div>
          )}
        </div>
      )}
    </Layout>
  );
}
