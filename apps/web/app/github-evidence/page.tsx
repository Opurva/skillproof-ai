'use client';

import {
  AlertTriangle,
  ArrowLeft,
  BadgeCheck,
  CheckCircle2,
  ExternalLink,
  GitFork,
  Github,
  Loader2,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Star,
  Trash2,
  TriangleAlert,
} from 'lucide-react';

import Link from 'next/link';
import { useRouter } from 'next/navigation';

import {
  FormEvent,
  useEffect,
  useState,
} from 'react';

import {
  getAccessToken,
} from '@/features/auth/auth-storage';

import {
  analyzeGitHubEvidence,
} from '@/features/evidence/evidence-service';

import type {
  GitHubEvidence,
} from '@/features/evidence/evidence-types';

import {
  connectGitHub,
  disconnectGitHub,
  getGitHubRepositories,
  getGitHubStatus,
  syncGitHub,
} from '@/features/github/github-service';

import type {
  GitHubConnectionStatus,
  GitHubRepository,
} from '@/features/github/github-types';

import {
  getResumes,
} from '@/features/resume/resume-service';

import type {
  ResumeSummary,
} from '@/features/resume/resume-types';

import {
  ApiError,
} from '@/lib/api-client';


export default function GitHubEvidencePage() {
  const router = useRouter();

  const [status, setStatus] =
    useState<GitHubConnectionStatus | null>(null);

  const [repositories, setRepositories] =
    useState<GitHubRepository[]>([]);

  const [resume, setResume] =
    useState<ResumeSummary | null>(null);

  const [evidence, setEvidence] =
    useState<GitHubEvidence | null>(null);

  const [username, setUsername] =
    useState('');

  const [loading, setLoading] =
    useState(true);

  const [working, setWorking] =
    useState(false);

  const [error, setError] =
    useState<string | null>(null);

  useEffect(() => {
    if (!getAccessToken()) {
      router.replace('/login');
      return;
    }

    async function loadPage() {
      try {
        setLoading(true);

        const [
          githubStatus,
          resumes,
        ] = await Promise.all([
          getGitHubStatus(),
          getResumes(),
        ]);

        setStatus(githubStatus);

        const latestResume =
          [...resumes].sort(
            (a, b) =>
              new Date(
                b.created_at,
              ).getTime() -
              new Date(
                a.created_at,
              ).getTime(),
          )[0];

        if (latestResume) {
          setResume(latestResume);
        }

        if (githubStatus.connected) {
          const repos =
            await getGitHubRepositories();

          setRepositories(repos);

          if (latestResume) {
            try {
              const result =
                await analyzeGitHubEvidence(
                  latestResume.id,
                );

              setEvidence(result);
            } catch {
              // Evidence can be run manually.
            }
          }
        }
      } catch (caughtError) {
        if (
          caughtError instanceof ApiError &&
          caughtError.status === 401
        ) {
          router.replace('/login');
          return;
        }

        setError(
          caughtError instanceof Error
            ? caughtError.message
            : 'Unable to load GitHub Intelligence.',
        );
      } finally {
        setLoading(false);
      }
    }

    void loadPage();
  }, [router]);


  async function handleConnect(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!username.trim()) {
      return;
    }

    try {
      setWorking(true);
      setError(null);

      const result =
        await connectGitHub(
          username.trim(),
        );

      setStatus({
        connected: true,
        connection:
          result.connection,
      });

      setUsername('');

      const repos =
        await getGitHubRepositories();

      setRepositories(repos);

      if (resume) {
        const analysis =
          await analyzeGitHubEvidence(
            resume.id,
          );

        setEvidence(analysis);
      }
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : 'Unable to connect GitHub.',
      );
    } finally {
      setWorking(false);
    }
  }


  async function handleSync() {
    try {
      setWorking(true);
      setError(null);

      const result =
        await syncGitHub();

      setStatus({
        connected: true,
        connection:
          result.connection,
      });

      const repos =
        await getGitHubRepositories();

      setRepositories(repos);

      if (resume) {
        const analysis =
          await analyzeGitHubEvidence(
            resume.id,
          );

        setEvidence(analysis);
      }
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : 'Unable to synchronize GitHub.',
      );
    } finally {
      setWorking(false);
    }
  }


  async function handleAnalyze() {
    if (!resume) {
      setError(
        'Upload a resume before running GitHub evidence analysis.',
      );
      return;
    }

    try {
      setWorking(true);
      setError(null);

      const result =
        await analyzeGitHubEvidence(
          resume.id,
        );

      setEvidence(result);
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : 'Unable to analyze GitHub evidence.',
      );
    } finally {
      setWorking(false);
    }
  }


  async function handleDisconnect() {
    try {
      setWorking(true);

      await disconnectGitHub();

      setStatus({
        connected: false,
        connection: null,
      });

      setRepositories([]);
      setEvidence(null);
    } catch (caughtError) {
      setError(
        caughtError instanceof Error
          ? caughtError.message
          : 'Unable to disconnect GitHub.',
      );
    } finally {
      setWorking(false);
    }
  }


  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#070910] text-white">
        <div className="text-center">
          <Loader2 className="mx-auto h-8 w-8 animate-spin text-violet-400" />

          <p className="mt-4 text-sm text-slate-500">
            Loading GitHub Intelligence...
          </p>
        </div>
      </main>
    );
  }


  const connection =
    status?.connection ?? null;


  return (
    <main className="min-h-screen bg-[#070910] text-white">
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -left-40 -top-40 h-[500px] w-[500px] rounded-full bg-violet-600/10 blur-[140px]" />

        <div className="absolute -right-40 top-52 h-[500px] w-[500px] rounded-full bg-cyan-500/10 blur-[150px]" />
      </div>


      <header className="relative border-b border-white/10 bg-[#070910]/80 backdrop-blur-xl">
        <div className="mx-auto flex h-20 max-w-[1400px] items-center justify-between px-6">
          <div className="flex items-center gap-4">
            <Link
              href="/dashboard"
              className="rounded-xl border border-white/10 p-2.5 text-slate-400 transition hover:bg-white/5 hover:text-white"
            >
              <ArrowLeft className="h-4 w-4" />
            </Link>

            <div>
              <div className="flex items-center gap-2">
                <Github className="h-5 w-5 text-violet-400" />

                <h1 className="font-semibold">
                  GitHub Evidence
                </h1>
              </div>

              <p className="mt-1 text-xs text-slate-500">
                Verify resume claims using real public projects
              </p>
            </div>
          </div>

          <div className="hidden items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-3 py-1.5 text-xs text-emerald-300 sm:flex">
            <ShieldCheck className="h-3.5 w-3.5" />
            Evidence Engine
          </div>
        </div>
      </header>


      <div className="relative mx-auto max-w-[1400px] px-6 py-10">

        <section className="mx-auto max-w-3xl text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500/20 to-cyan-400/10">
            <Github className="h-7 w-7 text-violet-300" />
          </div>

          <h2 className="mt-5 text-3xl font-semibold tracking-tight md:text-4xl">
            Claims are easy.
            <span className="bg-gradient-to-r from-violet-400 to-cyan-300 bg-clip-text text-transparent">
              {' '}
              Evidence is harder.
            </span>
          </h2>

          <p className="mx-auto mt-4 max-w-2xl text-sm leading-6 text-slate-400">
            SkillProof checks your repositories,
            README documentation and programming
            languages to verify the skills listed
            on your resume.
          </p>
        </section>


        {error && (
          <div className="mx-auto mt-8 flex max-w-5xl items-start gap-3 rounded-xl border border-red-400/20 bg-red-400/5 p-4 text-sm text-red-300">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
            {error}
          </div>
        )}


        {!status?.connected ? (
          <section className="mx-auto mt-10 max-w-2xl rounded-[28px] border border-white/10 bg-white/[0.025] p-7 md:p-9">
            <div className="text-center">
              <Github className="mx-auto h-10 w-10 text-slate-500" />

              <h3 className="mt-4 text-xl font-semibold">
                Connect your GitHub
              </h3>

              <p className="mt-2 text-sm text-slate-500">
                Only public profile and public
                repository information is analyzed.
              </p>
            </div>

            <form
              onSubmit={handleConnect}
              className="mt-7"
            >
              <label className="mb-2 block text-xs text-slate-400">
                GitHub username
              </label>

              <div className="flex flex-col gap-3 sm:flex-row">
                <input
                  value={username}
                  onChange={(event) =>
                    setUsername(
                      event.target.value,
                    )
                  }
                  placeholder="e.g. Opurva"
                  className="flex-1 rounded-xl border border-white/10 bg-[#0d1019] px-4 py-3 text-sm outline-none transition placeholder:text-slate-700 focus:border-violet-400/50"
                />

                <button
                  disabled={working}
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-cyan-500 px-5 py-3 text-sm font-semibold disabled:opacity-50"
                >
                  {working ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Github className="h-4 w-4" />
                  )}

                  Connect
                </button>
              </div>
            </form>
          </section>
        ) : (
          <>
            <section className="mx-auto mt-10 max-w-6xl rounded-[28px] border border-white/10 bg-white/[0.025] p-6 md:p-8">
              <div className="flex flex-col justify-between gap-6 md:flex-row md:items-center">
                <div className="flex items-center gap-4">
                  {connection?.avatar_url ? (
                    <img
                      src={connection.avatar_url}
                      alt={connection.github_username}
                      className="h-16 w-16 rounded-2xl border border-white/10 object-cover"
                    />
                  ) : (
                    <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-violet-400/10">
                      <Github className="h-7 w-7 text-violet-300" />
                    </div>
                  )}

                  <div>
                    <p className="text-xl font-semibold">
                      {connection?.display_name ??
                        connection?.github_username}
                    </p>

                    <a
                      href={connection?.profile_url}
                      target="_blank"
                      rel="noreferrer"
                      className="mt-1 inline-flex items-center gap-1 text-sm text-violet-400 hover:text-violet-300"
                    >
                      @{connection?.github_username}
                      <ExternalLink className="h-3 w-3" />
                    </a>

                    {connection?.bio && (
                      <p className="mt-2 max-w-xl text-xs leading-5 text-slate-500">
                        {connection.bio}
                      </p>
                    )}
                  </div>
                </div>

                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={() =>
                      void handleSync()
                    }
                    disabled={working}
                    className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-4 py-2.5 text-sm text-slate-300 hover:bg-white/[0.08] disabled:opacity-50"
                  >
                    <RefreshCw
                      className={`h-4 w-4 ${
                        working
                          ? 'animate-spin'
                          : ''
                      }`}
                    />
                    Sync
                  </button>

                  <button
                    onClick={() =>
                      void handleAnalyze()
                    }
                    disabled={working}
                    className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-slate-950 disabled:opacity-50"
                  >
                    <Sparkles className="h-4 w-4" />
                    Analyze Evidence
                  </button>

                  <button
                    onClick={() =>
                      void handleDisconnect()
                    }
                    disabled={working}
                    className="inline-flex items-center gap-2 rounded-xl border border-red-400/10 bg-red-400/5 px-4 py-2.5 text-sm text-red-300 disabled:opacity-50"
                  >
                    <Trash2 className="h-4 w-4" />
                    Disconnect
                  </button>
                </div>
              </div>

              <div className="mt-7 grid gap-3 sm:grid-cols-4">
                <Metric
                  label="Public repos"
                  value={String(
                    connection?.public_repos ??
                      0,
                  )}
                />

                <Metric
                  label="Synced repos"
                  value={String(
                    repositories.length,
                  )}
                />

                <Metric
                  label="Followers"
                  value={String(
                    connection?.followers ??
                      0,
                  )}
                />

                <Metric
                  label="Evidence Score"
                  value={
                    evidence
                      ? `${evidence.overall_evidence_score}/100`
                      : '--'
                  }
                />
              </div>
            </section>


            {evidence && (
              <EvidenceReport
                evidence={evidence}
              />
            )}


            <section className="mx-auto mt-6 max-w-6xl rounded-[24px] border border-white/10 bg-white/[0.025] p-6">
              <div className="flex items-center gap-2">
                <Github className="h-5 w-5 text-violet-400" />

                <h3 className="font-semibold">
                  Synced Repositories
                </h3>
              </div>

              <p className="mt-1 text-xs text-slate-500">
                Public projects currently available
                to the evidence engine
              </p>

              <div className="mt-5 grid gap-4 lg:grid-cols-2">
                {repositories.map(
                  (repository) => (
                    <RepositoryCard
                      key={repository.id}
                      repository={
                        repository
                      }
                    />
                  ),
                )}
              </div>
            </section>
          </>
        )}
      </div>
    </main>
  );
}


function EvidenceReport({
  evidence,
}: {
  evidence: GitHubEvidence;
}) {
  return (
    <section className="mx-auto mt-6 max-w-6xl">
      <div className="grid gap-5 lg:grid-cols-[320px_1fr]">
        <div className="rounded-[24px] border border-violet-400/15 bg-gradient-to-b from-violet-400/[0.07] to-transparent p-6">
          <p className="text-sm text-slate-400">
            Evidence Score
          </p>

          <p className="mt-5 text-5xl font-bold">
            {evidence.overall_evidence_score}
          </p>

          <p className="mt-1 text-xs text-slate-500">
            / 100
          </p>

          <div className="mt-6 rounded-xl border border-white/5 bg-black/10 p-4">
            <p className="text-2xl font-semibold text-emerald-300">
              {evidence.proven_skills_count}
            </p>

            <p className="mt-1 text-xs text-slate-500">
              of {evidence.claimed_skills_count}
              {' '}claimed skills proven
            </p>
          </div>
        </div>


        <div className="rounded-[24px] border border-white/10 bg-white/[0.025] p-6">
          <div className="flex items-center gap-2">
            <BadgeCheck className="h-5 w-5 text-emerald-400" />

            <h3 className="font-semibold">
              Strong GitHub Evidence
            </h3>
          </div>

          <div className="mt-5 flex flex-wrap gap-2">
            {evidence.strong_skills.map(
              (skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-400/10 bg-emerald-400/[0.06] px-3 py-2 text-xs text-emerald-200"
                >
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  {skill}
                </span>
              ),
            )}
          </div>

          <p className="mt-6 text-sm leading-6 text-slate-400">
            {evidence.summary}
          </p>
        </div>
      </div>


      <div className="mt-5 rounded-[24px] border border-amber-400/10 bg-amber-400/[0.02] p-6">
        <div className="flex items-center gap-2">
          <TriangleAlert className="h-5 w-5 text-amber-300" />

          <h3 className="font-semibold">
            Evidence Gaps
          </h3>
        </div>

        <div className="mt-5 flex flex-wrap gap-2">
          {evidence.evidence_gaps.map(
            (skill) => (
              <span
                key={skill}
                className="rounded-xl border border-amber-400/10 bg-amber-400/[0.06] px-3 py-2 text-xs text-amber-200"
              >
                {skill}
              </span>
            ),
          )}
        </div>
      </div>
    </section>
  );
}


function RepositoryCard({
  repository,
}: {
  repository: GitHubRepository;
}) {
  return (
    <div className="rounded-2xl border border-white/8 bg-black/10 p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <a
            href={repository.html_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 font-medium text-white hover:text-violet-300"
          >
            {repository.name}
            <ExternalLink className="h-3.5 w-3.5" />
          </a>

          <p className="mt-2 line-clamp-2 text-xs leading-5 text-slate-500">
            {repository.description ??
              'No description provided.'}
          </p>
        </div>

        {repository.primary_language && (
          <span className="rounded-lg bg-cyan-400/[0.06] px-2 py-1 text-[10px] text-cyan-300">
            {repository.primary_language}
          </span>
        )}
      </div>

      <div className="mt-4 flex items-center gap-4 text-xs text-slate-600">
        <span className="flex items-center gap-1">
          <Star className="h-3.5 w-3.5" />
          {repository.stars_count}
        </span>

        <span className="flex items-center gap-1">
          <GitFork className="h-3.5 w-3.5" />
          {repository.forks_count}
        </span>
      </div>

      {repository.topics.length > 0 && (
        <div className="mt-4 flex flex-wrap gap-1.5">
          {repository.topics
            .slice(0, 5)
            .map((topic) => (
              <span
                key={topic}
                className="rounded-md bg-white/[0.04] px-2 py-1 text-[10px] text-slate-500"
              >
                {topic}
              </span>
            ))}
        </div>
      )}
    </div>
  );
}


function Metric({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="rounded-xl border border-white/5 bg-black/10 p-4">
      <p className="text-xs text-slate-600">
        {label}
      </p>

      <p className="mt-1 text-xl font-semibold">
        {value}
      </p>
    </div>
  );
}