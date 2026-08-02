import Image from "next/image";

export default function Home() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-950">
      <main className="mx-auto flex min-h-screen max-w-5xl flex-col justify-center px-6 py-16 sm:px-10">
        <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex flex-col gap-8 lg:flex-row lg:items-center lg:justify-between">
            <div className="max-w-2xl">
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">Recruiter portal</p>
              <h1 className="mt-4 text-4xl font-semibold tracking-tight text-slate-950 sm:text-5xl">
                Manage candidates, interviews, and decisions.
              </h1>
              <p className="mt-4 max-w-xl text-base leading-7 text-slate-600">
                Log in or sign up to connect with the recruiter backend, review candidate matches, and run the interview workflow.
              </p>
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <a
                href="/login"
                className="inline-flex items-center justify-center rounded-2xl bg-slate-950 px-6 py-4 text-sm font-semibold text-white transition hover:bg-slate-800"
              >
                Recruiter Login
              </a>
              <a
                href="/signup"
                className="inline-flex items-center justify-center rounded-2xl border border-slate-200 px-6 py-4 text-sm font-semibold text-slate-950 transition hover:bg-slate-50"
              >
                Join as Recruiter
              </a>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
