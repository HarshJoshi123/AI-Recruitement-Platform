"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getApplicationDetail } from "@/lib/api";

interface ApplicationDetailPageProps {
  params: {
    jobId: string;
    applicationId: string;
  };
}

export default function ApplicationDetailPage({ params }: ApplicationDetailPageProps) {
  const [application, setApplication] = useState<any | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getApplicationDetail(params.jobId, params.applicationId)
      .then((data) => setApplication(data))
      .catch(() => setError("Unable to load application details. Please log in and try again."));
  }, [params.jobId, params.applicationId]);

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <div className="mx-auto max-w-5xl px-6 py-16">
        <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">Candidate detail</p>
              <h1 className="mt-2 text-4xl font-semibold tracking-tight">Application #{params.applicationId}</h1>
            </div>
            <Link href={`/jobs/${params.jobId}/applications`} className="text-sm font-semibold text-slate-950 hover:underline">
              Back to applications
            </Link>
          </div>

          {error ? (
            <div className="mt-6 rounded-3xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">{error}</div>
          ) : null}

          {!application && !error ? (
            <div className="mt-6 rounded-3xl border border-slate-200 bg-slate-50 p-6 text-sm text-slate-600">Loading application details...</div>
          ) : null}

          {application ? (
            <>
              <div className="mt-10 grid gap-6 lg:grid-cols-[1fr_280px]">
                <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
                  <p className="text-sm font-semibold text-slate-500">Match score</p>
                  <p className="mt-2 text-4xl font-semibold text-slate-950">{application.match_score ?? "N/A"}%</p>
                  <p className="mt-3 text-sm text-slate-600">{application.match_reason || "No match summary available."}</p>
                </div>

                <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
                  <p className="text-sm font-semibold text-slate-500">Backend endpoint</p>
                  <p className="mt-2 text-sm text-slate-600">GET /jobs/{params.jobId}/applications/{params.applicationId}</p>
                </div>
              </div>

              <div className="mt-10 space-y-6 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                <div>
                  <h2 className="text-xl font-semibold text-slate-950">Candidate summary</h2>
                  <p className="mt-3 text-sm leading-7 text-slate-600">
                    {application.candidate.name} ({application.candidate.email}) has {application.experience ?? "N/A"} years of experience.
                  </p>
                </div>
                <div>
                  <h2 className="text-xl font-semibold text-slate-950">Resume summary</h2>
                  <p className="mt-3 text-sm leading-7 text-slate-600 whitespace-pre-line">
                    {application.resume_text_redacted || "No resume summary available."}
                  </p>
                </div>
                <div>
                  <h2 className="text-xl font-semibold text-slate-950">Skills</h2>
                  <p className="mt-3 text-sm leading-7 text-slate-600">{application.skills?.join(", ") || "Not available"}</p>
                </div>
              </div>
            </>
          ) : null}
        </div>
      </div>
    </main>
  );
}
