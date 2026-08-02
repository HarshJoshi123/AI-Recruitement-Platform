import Link from "next/link";

interface JobDetailPageProps {
  params: Promise<{
    jobId: string;
  }>;
}

export default async function JobDetailPage({
  params,
}: JobDetailPageProps) {
  const { jobId } = await params;

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <div className="mx-auto max-w-5xl px-6 py-16">
        <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">
                Job detail
              </p>
              <h1 className="mt-2 text-4xl font-semibold tracking-tight">
                Job #{jobId}
              </h1>
            </div>

            <div className="flex flex-col gap-3 sm:items-end">
              <Link
                href={`/jobs/${jobId}/applications`}
                className="rounded-2xl bg-slate-950 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800"
              >
                View applications
              </Link>

              <Link
                href="/jobs"
                className="text-sm font-semibold text-slate-950 hover:underline"
              >
                Back to jobs
              </Link>
            </div>
          </div>

          <div className="mt-10 grid gap-6 lg:grid-cols-[1fr_280px]">
            <div className="rounded-3xl border border-slate-200 bg-slate-50 p-6">
              <p className="text-sm font-semibold text-slate-500">
                Public apply link
              </p>

              <a
                href={`/apply/${jobId}`}
                className="mt-2 block break-all text-sm text-slate-700 hover:underline"
              >
                {`http://localhost:3000/apply/${jobId}`}
              </a>
            </div>
          </div>

          <div className="mt-10 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-slate-950">
              Job information
            </h2>

            <div className="mt-4 space-y-3 text-sm text-slate-600">
              <p>
                <span className="font-semibold text-slate-900">Title:</span>{" "}
                Product Marketing Manager
              </p>

              <p>
                <span className="font-semibold text-slate-900">Location:</span>{" "}
                Remote
              </p>

              <p>
                <span className="font-semibold text-slate-900">Status:</span>{" "}
                Open
              </p>

              <p className="text-slate-500">
                This page is the frontend route for /jobs/[jobId].
              </p>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}