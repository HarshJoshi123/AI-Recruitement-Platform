"use client"
import Link from "next/link";

import { FormEvent, useState } from "react";
import { createJob } from "@/lib/api";

export default function NewJobPage() {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [skills, setSkills] = useState("");
  const [experience, setExperience] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setSuccess(null);
    setLoading(true);

    try {
      await createJob({
        title,
        description,
        skills: skills.split(",").map((skill) => skill.trim()).filter(Boolean),
        experience_required: experience,
      });
      setSuccess("Job created successfully.");
      setTitle("");
      setDescription("");
      setSkills("");
      setExperience(0);
    } catch (err) {
      setError("Unable to create job. Please check your login and try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <div className="mx-auto max-w-3xl px-6 py-16">
        <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-xl shadow-slate-200/50">
          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-500">Create job</p>
              <h1 className="mt-2 text-4xl font-semibold tracking-tight">New job posting</h1>
            </div>
            <Link href="/jobs" className="text-sm font-semibold text-slate-950 hover:underline">
              Back to jobs
            </Link>
          </div>

          <form className="mt-10 space-y-6" onSubmit={handleSubmit}>
            {error ? <div className="rounded-3xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">{error}</div> : null}
            {success ? <div className="rounded-3xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-700">{success}</div> : null}

            <div className="grid gap-6">
              <label className="block">
                <span className="text-sm font-medium text-slate-700">Title</span>
                <input
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-950 outline-none focus:border-slate-900"
                  placeholder="Product Marketing Manager"
                  required
                />
              </label>

              <label className="block">
                <span className="text-sm font-medium text-slate-700">Description</span>
                <textarea
                  value={description}
                  onChange={(event) => setDescription(event.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-950 outline-none focus:border-slate-900"
                  placeholder="Describe the role and responsibilities"
                  rows={5}
                  required
                />
              </label>

              <label className="block">
                <span className="text-sm font-medium text-slate-700">Skills</span>
                <input
                  value={skills}
                  onChange={(event) => setSkills(event.target.value)}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-950 outline-none focus:border-slate-900"
                  placeholder="marketing, SaaS, analytics"
                  required
                />
              </label>

              <label className="block">
                <span className="text-sm font-medium text-slate-700">Experience required</span>
                <input
                  type="number"
                  value={experience}
                  onChange={(event) => setExperience(Number(event.target.value))}
                  className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-950 outline-none focus:border-slate-900"
                  placeholder="3"
                  min={0}
                  required
                />
              </label>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="mt-4 w-full rounded-2xl bg-slate-950 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-70"
            >
              {loading ? "Creating job..." : "Create job"}
            </button>
          </form>
        </div>
      </div>
    </main>
  );
}
