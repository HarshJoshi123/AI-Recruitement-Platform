"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getJobs } from "@/lib/api";

export default function JobsPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getJobs()
      .then((data) => setJobs(data || []))
      .catch(() => setError("Unable to load jobs. Please log in and try again."));
  }, []);

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <div className="mx-auto max-w-5xl px-6 py-16">
        <div className="flex flex-col gap-6 rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">Jobs</p>
              <h1 className="mt-2 text-4xl font-semibold tracking-tight">Your job listings</h1>
            </div>
            <Link
              href="/jobs/new"
              className="inline-flex items-center justify-center rounded-2xl bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800"
            >
              Create new job
            </Link>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
            <p className="text-sm font-semibold text-slate-500">Backend endpoint</p>
            <p className="mt-2 text-sm text-slate-600">GET /jobs</p>
          </div>

          {error ? (
            <div className="rounded-3xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">
              {error}
            </div>
          ) : null}

          <div className="grid gap-4">
            {jobs.length === 0 ? (
              <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6 text-sm text-slate-600">
                No jobs found. Create a new job to get started.
              </div>
            ) : (
              jobs.map((job) => (
                <article key={job.id} className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <h2 className="text-xl font-semibold text-slate-950">{job.title}</h2>
                      <p className="mt-1 text-sm text-slate-500">{job.status} · {job.experience_required} years</p>
                    </div>
                    <Link href={`/jobs/${job.id}`} className="text-sm font-semibold text-slate-950 hover:underline">
                      View job
                    </Link>
                  </div>
                  <div className="mt-4 grid gap-2 sm:grid-cols-3">
                    <span className="rounded-2xl bg-slate-50 px-3 py-2 text-sm text-slate-600">{job.applications?.length || 0} applications</span>
                    <span className="rounded-2xl bg-slate-50 px-3 py-2 text-sm text-slate-600">Ranked candidates</span>
                    <span className="rounded-2xl bg-slate-50 px-3 py-2 text-sm text-slate-600">Public apply link ready</span>
                  </div>
                </article>
              ))
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
