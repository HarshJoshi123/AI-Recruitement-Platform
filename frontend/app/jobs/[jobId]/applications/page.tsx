"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { getJobApplications } from "@/lib/api";

interface JobApplicationsPageProps {
  params: {
    jobId: string;
  };
}

export default function JobApplicationsPage({ params }: JobApplicationsPageProps) {
  const resolvedParams = React.use(params);
  const jobId = resolvedParams.jobId;

  const [applications, setApplications] = useState<any[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getJobApplications(jobId)
      .then((data) => setApplications(data || []))
      .catch(() => setError("Unable to load applications. Please log in and try again."));
  }, [jobId]);

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <div className="mx-auto max-w-5xl px-6 py-16">
        <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">Applications</p>
              <h1 className="mt-2 text-4xl font-semibold tracking-tight">Candidates for job #{jobId}</h1>
            </div>
            <Link href={`/jobs/${jobId}`} className="text-sm font-semibold text-slate-950 hover:underline">
              Back to job
            </Link>
          </div>

          <div className="mt-10 grid gap-4">
            <article className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
              <p className="text-sm font-semibold text-slate-500">Backend endpoint</p>
              <p className="mt-2 text-sm text-slate-600">GET /jobs/{jobId}/applications</p>
            </article>

            {error ? (
              <div className="rounded-3xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">{error}</div>
            ) : null}

            <div className="grid gap-4">
              {applications.length === 0 ? (
                <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6 text-sm text-slate-600">
                  No applications found for this job.
                </div>
              ) : (
                applications.map((app) => (
                  <article key={app.id} className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                      <div>
                        <h2 className="text-lg font-semibold text-slate-950">{app.candidate.name}</h2>
                        <p className="text-sm text-slate-500">Match score: {app.match_score ?? "N/A"}</p>
                      </div>
                      <Link
                        href={`/jobs/${jobId}/applications/${app.id}`}
                        className="rounded-2xl bg-slate-950 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-800"
                      >
                        View candidate
                      </Link>
                    </div>
                  </article>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
