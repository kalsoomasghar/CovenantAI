'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';

export function Layout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex items-center justify-between h-14">
          <Link href="/dashboard" className="text-xl font-semibold text-slate-900">CovenantAI</Link>
          <nav className="flex items-center gap-6">
            <Link
              href="/dashboard"
              className={`text-sm font-medium ${pathname === '/dashboard' ? 'text-sky-600' : 'text-slate-600 hover:text-slate-900'}`}
            >
              Documents
            </Link>
            <Link
              href="/search"
              className={`text-sm font-medium ${pathname === '/search' ? 'text-sky-600' : 'text-slate-600 hover:text-slate-900'}`}
            >
              Search
            </Link>
            <span className="text-slate-500 text-sm">{user?.email}</span>
            <button
              onClick={() => { logout(); router.push('/'); }}
              className="text-sm text-slate-600 hover:text-slate-900"
            >
              Sign out
            </button>
          </nav>
        </div>
      </header>
      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-8">{children}</main>
    </div>
  );
}
