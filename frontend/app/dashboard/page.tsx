"use client"
import { useEffect, useState } from "react";
import { getDashboard } from "@/lib/api";

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState<{
    total_jobs: number;
    open_jobs: number;
    total_applications: number;
    applications_by_status: Record<string, number>;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getDashboard()
      .then((data) => setDashboard(data))
      .catch(() => setError("Unable to load dashboard. Please log in and try again."));
  }, []);

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <div className="mx-auto max-w-5xl px-6 py-16">
        <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">Recruiter dashboard</p>
              <h1 className="mt-4 text-4xl font-semibold tracking-tight">Overview</h1>
              <p className="mt-4 text-base leading-7 text-slate-600">
                Quick access to jobs, applications, and recruiter performance stats.
              </p>
            </div>
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
              <a
                href="/jobs"
                className="inline-flex items-center justify-center rounded-2xl border border-slate-200 bg-white px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-slate-50"
              >
                View jobs
              </a>
              <a
                href="/jobs/new"
                className="inline-flex items-center justify-center rounded-2xl bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800"
              >
                Create job
              </a>
            </div>
          </div>

          {error ? (
            <div className="mt-6 rounded-3xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">{error}</div>
          ) : null}

          <div className="mt-10 grid gap-4 sm:grid-cols-3">
            <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
              <p className="text-sm font-semibold text-slate-500">Total jobs</p>
              <p className="mt-4 text-3xl font-semibold text-slate-950">{dashboard?.total_jobs ?? "..."}</p>
            </div>
            <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
              <p className="text-sm font-semibold text-slate-500">Total applications</p>
              <p className="mt-4 text-3xl font-semibold text-slate-950">{dashboard?.total_applications ?? "..."}</p>
            </div>
            <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
              <p className="text-sm font-semibold text-slate-500">Open jobs</p>
              <p className="mt-4 text-3xl font-semibold text-slate-950">{dashboard?.open_jobs ?? "..."}</p>
            </div>
          </div>

          <div className="mt-10 rounded-3xl border border-slate-200 bg-white p-6">
            <p className="text-sm font-semibold uppercase tracking-[0.3em] text-slate-500">Application status</p>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              {dashboard ? (
                Object.entries(dashboard.applications_by_status).map(([status, count]) => (
                  <div key={status} className="rounded-3xl border border-slate-200 bg-slate-50 p-4">
                    <p className="text-sm text-slate-600">{status.replace(/_/g, " ")}</p>
                    <p className="mt-2 text-2xl font-semibold text-slate-950">{count}</p>
                  </div>
                ))
              ) : (
                <div className="rounded-3xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">Loading status breakdown...</div>
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
