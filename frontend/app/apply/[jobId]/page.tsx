"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { getPublicApply, submitPublicApplication } from "@/lib/api";

interface ApplyPageProps {
  params: {
    jobId: string;
  };
}

export default function ApplyPage({ params }: ApplyPageProps) {
  const resolvedParams = React.use(params);
  const jobId = resolvedParams.jobId;

  const [job, setJob] = useState<any | null>(null);
  const [isSignedIn, setIsSignedIn] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    name: "",
    email: "",
    phone: "",
    skills: "",
    experience: "",
    resume_text: "",
  });

  useEffect(() => {
    setIsSignedIn(typeof window !== "undefined" && Boolean(localStorage.getItem("recruiter_token")));
    getPublicApply(jobId)
      .then((data) => setJob(data))
      .catch((e) => setError(String(e)));
  }, [jobId]);

  const onSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setSuccess(null);

    if (isSignedIn) {
      setError("Recruiters cannot apply using this public form while signed in.");
      return;
    }

    setLoading(true);

    try {
      await submitPublicApplication(jobId, {
        name: form.name,
        email: form.email,
        phone: form.phone || undefined,
        skills: form.skills.split(",").map((skill) => skill.trim()).filter(Boolean),
        experience: Number(form.experience),
        resume_text: form.resume_text,
      });
      setSuccess("Application submitted successfully. Thank you!");
      setForm({ name: "", email: "", phone: "", skills: "", experience: "", resume_text: "" });
    } catch (err) {
      setError("Unable to submit application. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const updateField = (field: string, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <div className="mx-auto max-w-4xl px-6 py-16">
        <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">Public apply</p>
              <h1 className="mt-2 text-4xl font-semibold tracking-tight">Apply for job #{jobId}</h1>
            </div>
            <Link href="/" className="text-sm font-semibold text-slate-950 hover:underline">
              Back to home
            </Link>
          </div>

          {isSignedIn ? (
            <div className="mt-6 rounded-3xl border border-amber-200 bg-amber-50 p-6 text-sm text-amber-800">
              You are signed in as a recruiter. Public applicants must use this page without signing in.
            </div>
          ) : null}

          {error ? (
            <div className="mt-6 rounded-3xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">{error}</div>
          ) : null}
          {success ? (
            <div className="mt-6 rounded-3xl border border-emerald-200 bg-emerald-50 p-6 text-sm text-emerald-700">{success}</div>
          ) : null}

          {job ? (
            <div className="mt-8 space-y-6 rounded-3xl border border-slate-200 bg-slate-50 p-6">
              <div>
                <h2 className="text-xl font-semibold text-slate-950">{job.title}</h2>
                <p className="mt-2 text-sm text-slate-600">{job.description}</p>
              </div>
              <div className="grid gap-2 sm:grid-cols-2">
                <span className="rounded-2xl bg-white px-4 py-3 text-sm text-slate-700">Experience required: {job.experience_required}</span>
                <span className="rounded-2xl bg-white px-4 py-3 text-sm text-slate-700">Status: {job.status}</span>
              </div>
            </div>
          ) : null}

          <form className="mt-8 space-y-6" onSubmit={onSubmit}>
            <div className="grid gap-6">
              <label className="block">
                <span className="text-sm font-medium text-slate-700">Full name</span>
                <input
                  value={form.name}
                  onChange={(e) => updateField("name", e.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-900"
                  placeholder="Jane Doe"
                  required
                  disabled={isSignedIn}
                />
              </label>
              <label className="block">
                <span className="text-sm font-medium text-slate-700">Email</span>
                <input
                  type="email"
                  value={form.email}
                  onChange={(e) => updateField("email", e.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-900"
                  placeholder="jane@example.com"
                  required
                  disabled={isSignedIn}
                />
              </label>
              <label className="block">
                <span className="text-sm font-medium text-slate-700">Phone</span>
                <input
                  value={form.phone}
                  onChange={(e) => updateField("phone", e.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-900"
                  placeholder="(555) 123-4567"
                  disabled={isSignedIn}
                />
              </label>
              <label className="block">
                <span className="text-sm font-medium text-slate-700">Skills</span>
                <input
                  value={form.skills}
                  onChange={(e) => updateField("skills", e.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-900"
                  placeholder="marketing, SaaS, analytics"
                  required
                  disabled={isSignedIn}
                />
              </label>
              <label className="block">
                <span className="text-sm font-medium text-slate-700">Experience (years)</span>
                <input
                  type="number"
                  min={0}
                  value={form.experience}
                  onChange={(e) => updateField("experience", e.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-900"
                  placeholder="3"
                  required
                  disabled={isSignedIn}
                />
              </label>
              <label className="block">
                <span className="text-sm font-medium text-slate-700">Resume text</span>
                <textarea
                  value={form.resume_text}
                  onChange={(e) => updateField("resume_text", e.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-900"
                  rows={6}
                  placeholder="Paste your resume or summary here"
                  disabled={isSignedIn}
                />
              </label>
            </div>

            <button
              type="submit"
              disabled={loading || isSignedIn}
              className="mt-4 w-full rounded-2xl bg-slate-950 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-70"
            >
              {loading ? "Submitting application..." : "Submit application"}
            </button>
          </form>
        </div>
      </div>
    </main>
  );
}
