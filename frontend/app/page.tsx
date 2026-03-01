import Link from 'next/link';

export default function HomePage() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 text-white">
      <div className="text-center max-w-2xl px-6">
        <h1 className="text-4xl font-bold tracking-tight mb-2">CovenantAI</h1>
        <p className="text-slate-300 text-lg mb-8">Extraction-as-a-Service — Convert credit agreements and SME financial statements into structured, audit-ready data.</p>
        <div className="flex gap-4 justify-center flex-wrap">
          <Link
            href="/login"
            className="px-6 py-3 rounded-lg bg-sky-500 hover:bg-sky-600 text-white font-medium transition"
          >
            Sign in
          </Link>
          <Link
            href="/signup"
            className="px-6 py-3 rounded-lg border border-slate-500 hover:border-sky-500 text-slate-200 font-medium transition"
          >
            Sign up
          </Link>
          <Link
            href="/dashboard"
            className="px-6 py-3 rounded-lg border border-slate-500 hover:border-sky-500 text-slate-200 font-medium transition"
          >
            Dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
