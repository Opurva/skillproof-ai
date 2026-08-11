'use client';

import {
  ArrowLeft,
  Award,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  CircleAlert,
  FileText,
  Lightbulb,
  Loader2,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  TriangleAlert,
} from 'lucide-react';

import Link from 'next/link';
import { useRouter } from 'next/navigation';

import {
  useEffect,
  useMemo,
  useState,
} from 'react';

import {
  analyzeCareer,
  getCareerRoles,
} from '@/features/career/career-service';

import type {
  CareerAnalysis,
  CareerRole,
} from '@/features/career/career-types';

import {
  getAccessToken,
} from '@/features/auth/auth-storage';

import {
  getResumes,
} from '@/features/resume/resume-service';

import type {
  ResumeSummary,
} from '@/features/resume/resume-types';

import {
  ApiError,
} from '@/lib/api-client';


export default function CareerReadinessPage() {
  const router = useRouter();

  const [roles, setRoles] =
    useState<CareerRole[]>([]);

  const [resumes, setResumes] =
    useState<ResumeSummary[]>([]);

  const [selectedRole, setSelectedRole] =
    useState('');

  const [selectedResumeId, setSelectedResumeId] =
    useState('');

  const [analysis, setAnalysis] =
    useState<CareerAnalysis | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [analyzing, setAnalyzing] =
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
          roleResults,
          resumeResults,
        ] = await Promise.all([
          getCareerRoles(),
          getResumes(),
        ]);

        setRoles(roleResults);
        setResumes(resumeResults);

        if (roleResults.length > 0) {
          const dataAnalyst =
            roleResults.find(
              (role) =>
                role.name ===
                'Data Analyst',
            );

          setSelectedRole(
            dataAnalyst?.name ??
              roleResults[0]?.name ??
              '',
          );
        }

        if (resumeResults.length > 0) {
          const latestResume =
            [...resumeResults].sort(
              (a, b) =>
                new Date(
                  b.created_at,
                ).getTime() -
                new Date(
                  a.created_at,
                ).getTime(),
            )[0];

          if (latestResume) {
            setSelectedResumeId(
              latestResume.id,
            );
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
            : 'Unable to load Career Intelligence.',
        );
      } finally {
        setLoading(false);
      }
    }

    void loadPage();
  }, [router]);


  const activeRole =
    useMemo(
      () =>
        roles.find(
          (role) =>
            role.name ===
            selectedRole,
        ) ?? null,
      [
        roles,
        selectedRole,
      ],
    );


  async function handleAnalyze() {
    if (!selectedResumeId) {
      setError(
        'Upload a resume before running career readiness analysis.',
      );
      return;
    }

    if (!selectedRole) {
      setError(
        'Choose a target role.',
      );
      return;
    }

    try {
      setAnalyzing(true);
      setError(null);

      const result =
        await analyzeCareer(
          selectedResumeId,
          selectedRole,
        );

      setAnalysis(result);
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
          : 'Unable to analyze career readiness.',
      );
    } finally {
      setAnalyzing(false);
    }
  }


  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#070910] text-white">
        <div className="text-center">
          <Loader2 className="mx-auto h-8 w-8 animate-spin text-violet-400" />

          <p className="mt-4 text-sm text-slate-500">
            Loading Career Intelligence...
          </p>
        </div>
      </main>
    );
  }


  return (
    <main className="min-h-screen bg-[#070910] text-white">
      {/* Glow */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -left-40 -top-40 h-[500px] w-[500px] rounded-full bg-violet-600/10 blur-[140px]" />

        <div className="absolute -right-40 top-52 h-[500px] w-[500px] rounded-full bg-cyan-500/10 blur-[150px]" />
      </div>


      {/* Header */}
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
                <Target className="h-5 w-5 text-cyan-400" />

                <h1 className="font-semibold">
                  Career Readiness
                </h1>
              </div>

              <p className="mt-1 text-xs text-slate-500">
                Role-based skill-gap intelligence
              </p>
            </div>
          </div>

          <div className="hidden items-center gap-2 rounded-full border border-violet-400/20 bg-violet-400/5 px-3 py-1.5 text-xs text-violet-300 sm:flex">
            <Sparkles className="h-3.5 w-3.5" />
            SkillProof Career Engine
          </div>
        </div>
      </header>


      <div className="relative mx-auto max-w-[1400px] px-6 py-10">

        {/* Intro */}
        <section className="mx-auto max-w-3xl text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500/20 to-cyan-400/10">
            <Target className="h-7 w-7 text-cyan-300" />
          </div>

          <h2 className="mt-5 text-3xl font-semibold tracking-tight md:text-4xl">
            How ready are you for your
            <span className="bg-gradient-to-r from-violet-400 to-cyan-300 bg-clip-text text-transparent">
              {' '}
              target role?
            </span>
          </h2>

          <p className="mx-auto mt-4 max-w-2xl text-sm leading-6 text-slate-400">
            SkillProof compares the skills
            detected in your resume against
            the actual requirements of your
            selected career role.
          </p>
        </section>


        {/* Selector */}
        <section className="mx-auto mt-10 max-w-5xl rounded-[28px] border border-white/10 bg-white/[0.025] p-6 md:p-8">

          <div className="grid gap-5 md:grid-cols-2">

            {/* Resume */}
            <div>
              <label className="mb-2 block text-xs font-medium text-slate-400">
                Resume
              </label>

              {resumes.length ? (
                <select
                  value={selectedResumeId}
                  onChange={(event) =>
                    setSelectedResumeId(
                      event.target.value,
                    )
                  }
                  className="w-full rounded-xl border border-white/10 bg-[#0d1019] px-4 py-3 text-sm text-white outline-none transition focus:border-violet-400/50"
                >
                  {resumes.map(
                    (resume) => (
                      <option
                        key={resume.id}
                        value={resume.id}
                      >
                        {resume.filename}
                        {' · ATS '}
                        {resume.ats_score}
                      </option>
                    ),
                  )}
                </select>
              ) : (
                <Link
                  href="/resume-intelligence"
                  className="flex w-full items-center justify-between rounded-xl border border-amber-400/20 bg-amber-400/5 px-4 py-3 text-sm text-amber-200"
                >
                  Upload a resume first
                  <ChevronRight className="h-4 w-4" />
                </Link>
              )}
            </div>


            {/* Role */}
            <div>
              <label className="mb-2 block text-xs font-medium text-slate-400">
                Target Role
              </label>

              <select
                value={selectedRole}
                onChange={(event) => {
                  setSelectedRole(
                    event.target.value,
                  );

                  setAnalysis(null);
                }}
                className="w-full rounded-xl border border-white/10 bg-[#0d1019] px-4 py-3 text-sm text-white outline-none transition focus:border-cyan-400/50"
              >
                {roles.map(
                  (role) => (
                    <option
                      key={role.id}
                      value={role.name}
                    >
                      {role.name}
                    </option>
                  ),
                )}
              </select>
            </div>
          </div>


          {activeRole && (
            <div className="mt-6 rounded-2xl border border-white/5 bg-black/10 p-5">
              <p className="text-sm font-medium text-white">
                {activeRole.name}
              </p>

              <p className="mt-2 text-xs leading-5 text-slate-500">
                {activeRole.description}
              </p>

              <div className="mt-5 grid gap-4 md:grid-cols-2">
                <SkillRequirementBlock
                  title="Essential Skills"
                  skills={
                    activeRole.essential_skills
                  }
                  required
                />

                <SkillRequirementBlock
                  title="Bonus Skills"
                  skills={
                    activeRole.bonus_skills
                  }
                />
              </div>
            </div>
          )}


          <button
            type="button"
            onClick={() =>
              void handleAnalyze()
            }
            disabled={
              analyzing ||
              !selectedResumeId ||
              !selectedRole
            }
            className="mt-6 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-cyan-500 px-5 py-3 text-sm font-semibold transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {analyzing ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Analyzing readiness...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Analyze Career Readiness
              </>
            )}
          </button>


          {error && (
            <div className="mt-4 flex items-start gap-3 rounded-xl border border-red-400/20 bg-red-400/5 p-4 text-sm text-red-300">
              <CircleAlert className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}
        </section>


        {analysis ? (
          <CareerResults
            analysis={analysis}
          />
        ) : (
          <section className="mx-auto mt-10 max-w-5xl rounded-[24px] border border-white/8 bg-white/[0.02] p-8 text-center">
            <BrainCircuit className="mx-auto h-8 w-8 text-slate-600" />

            <p className="mt-4 text-sm text-slate-400">
              Choose your target role and
              run the analysis.
            </p>

            <p className="mt-1 text-xs text-slate-600">
              Your readiness score and
              personalized skill-gap plan
              will appear here.
            </p>
          </section>
        )}
      </div>
    </main>
  );
}


function CareerResults({
  analysis,
}: {
  analysis: CareerAnalysis;
}) {
  return (
    <section className="mx-auto mt-12 max-w-6xl">

      {/* Heading */}
      <div className="mb-5 flex items-center gap-2">
        <Award className="h-5 w-5 text-violet-400" />

        <h2 className="text-xl font-semibold">
          Career Readiness Report
        </h2>
      </div>


      {/* Score + Breakdown */}
      <div className="grid gap-5 lg:grid-cols-[320px_1fr]">

        <div className="rounded-[24px] border border-cyan-400/15 bg-gradient-to-b from-cyan-400/[0.06] to-transparent p-6">

          <p className="text-sm text-slate-400">
            Readiness Score
          </p>

          <div className="mt-6 flex justify-center">
            <ScoreCircle
              score={
                analysis.readiness_score
              }
            />
          </div>

          <p className="mt-5 text-center text-xl font-semibold">
            {analysis.target_role}
          </p>

          <p className="mt-2 text-center text-sm text-emerald-400">
            {analysis.readiness_level}
          </p>
        </div>


        <div className="rounded-[24px] border border-white/10 bg-white/[0.025] p-6">

          <div className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-violet-400" />

            <h3 className="font-semibold">
              Score Breakdown
            </h3>
          </div>

          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            <BreakdownCard
              label="Essential Skill Coverage"
              value={
                analysis.score_breakdown
                  .essential_skill_coverage
              }
            />

            <BreakdownCard
              label="Bonus Skill Coverage"
              value={
                analysis.score_breakdown
                  .bonus_skill_coverage
              }
            />

            <BreakdownCard
              label="Resume Quality"
              value={
                analysis.score_breakdown
                  .resume_quality
              }
            />

            <BreakdownCard
              label="Final Readiness"
              value={
                analysis.score_breakdown
                  .final_score
              }
            />
          </div>
        </div>
      </div>


      {/* Matched / Missing */}
      <div className="mt-5 grid gap-5 lg:grid-cols-2">

        <div className="rounded-[24px] border border-emerald-400/10 bg-emerald-400/[0.025] p-6">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-5 w-5 text-emerald-400" />

            <h3 className="font-semibold">
              Matched Skills
            </h3>
          </div>

          <p className="mt-1 text-xs text-slate-500">
            Skills your resume already
            demonstrates
          </p>

          <div className="mt-5 flex flex-wrap gap-2">
            {analysis.matched_skills.length ? (
              analysis.matched_skills.map(
                (skill) => (
                  <span
                    key={skill}
                    className="rounded-xl border border-emerald-400/10 bg-emerald-400/[0.06] px-3 py-2 text-xs text-emerald-200"
                  >
                    {skill}
                  </span>
                ),
              )
            ) : (
              <p className="text-xs text-slate-600">
                No essential skills matched.
              </p>
            )}
          </div>


          {analysis.matched_bonus_skills.length >
            0 && (
            <>
              <p className="mt-6 text-xs font-medium uppercase tracking-[0.12em] text-slate-500">
                Bonus Skills
              </p>

              <div className="mt-3 flex flex-wrap gap-2">
                {analysis.matched_bonus_skills.map(
                  (skill) => (
                    <span
                      key={skill}
                      className="rounded-xl border border-violet-400/10 bg-violet-400/[0.06] px-3 py-2 text-xs text-violet-200"
                    >
                      {skill}
                    </span>
                  ),
                )}
              </div>
            </>
          )}
        </div>


        <div className="rounded-[24px] border border-amber-400/10 bg-amber-400/[0.025] p-6">
          <div className="flex items-center gap-2">
            <TriangleAlert className="h-5 w-5 text-amber-300" />

            <h3 className="font-semibold">
              Missing Essential Skills
            </h3>
          </div>

          <p className="mt-1 text-xs text-slate-500">
            Highest-priority gaps for this
            role
          </p>

          <div className="mt-5 space-y-3">
            {analysis
              .missing_essential_skills
              .length ? (
              analysis.missing_essential_skills.map(
                (
                  skill,
                  index,
                ) => (
                  <div
                    key={skill}
                    className="flex items-center gap-3 rounded-xl border border-white/5 bg-black/10 px-4 py-3"
                  >
                    <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-amber-400/10 text-xs font-semibold text-amber-300">
                      {index + 1}
                    </div>

                    <span className="text-sm text-slate-300">
                      {skill}
                    </span>
                  </div>
                ),
              )
            ) : (
              <div className="rounded-xl border border-emerald-400/10 bg-emerald-400/5 p-4 text-sm text-emerald-300">
                All essential skills are
                currently matched.
              </div>
            )}
          </div>
        </div>
      </div>


      {/* Recommendations */}
      <div className="mt-5 grid gap-5 lg:grid-cols-2">

        <AdviceCard
          title="Recommendations"
          icon={Lightbulb}
          items={
            analysis.recommendations
          }
          accent="amber"
        />

        <AdviceCard
          title="Next Steps"
          icon={Target}
          items={
            analysis.next_steps
          }
          accent="violet"
        />
      </div>


      {/* Strengths / Gaps */}
      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <AdviceCard
          title="Career Strengths"
          icon={CheckCircle2}
          items={
            analysis.strengths
          }
          accent="green"
        />

        <AdviceCard
          title="Career Gaps"
          icon={TriangleAlert}
          items={
            analysis.gaps
          }
          accent="red"
        />
      </div>


      <div className="mt-8 flex justify-center">
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm text-slate-300 transition hover:bg-white/[0.08]"
        >
          Back to Dashboard
        </Link>
      </div>
    </section>
  );
}


function SkillRequirementBlock({
  title,
  skills,
  required = false,
}: {
  title: string;
  skills: string[];
  required?: boolean;
}) {
  return (
    <div>
      <p className="text-xs font-medium text-slate-500">
        {title}
      </p>

      <div className="mt-3 flex flex-wrap gap-2">
        {skills.map(
          (skill) => (
            <span
              key={skill}
              className={`rounded-lg border px-2.5 py-1.5 text-[11px] ${
                required
                  ? 'border-cyan-400/10 bg-cyan-400/[0.05] text-cyan-200'
                  : 'border-violet-400/10 bg-violet-400/[0.05] text-violet-200'
              }`}
            >
              {skill}
            </span>
          ),
        )}
      </div>
    </div>
  );
}


function ScoreCircle({
  score,
}: {
  score: number;
}) {
  const safeScore =
    Math.max(
      0,
      Math.min(
        100,
        score,
      ),
    );

  const radius = 62;

  const circumference =
    2 * Math.PI * radius;

  const offset =
    circumference -
    (safeScore / 100) *
      circumference;

  return (
    <div className="relative flex h-40 w-40 items-center justify-center">
      <svg
        viewBox="0 0 160 160"
        className="absolute inset-0 -rotate-90"
      >
        <circle
          cx="80"
          cy="80"
          r={radius}
          fill="none"
          stroke="rgba(255,255,255,0.06)"
          strokeWidth="12"
        />

        <circle
          cx="80"
          cy="80"
          r={radius}
          fill="none"
          stroke="url(#careerGradient)"
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={
            circumference
          }
          strokeDashoffset={
            offset
          }
        />

        <defs>
          <linearGradient
            id="careerGradient"
            x1="0"
            y1="0"
            x2="1"
            y2="1"
          >
            <stop
              offset="0%"
              stopColor="#8b5cf6"
            />

            <stop
              offset="100%"
              stopColor="#22d3ee"
            />
          </linearGradient>
        </defs>
      </svg>

      <div className="text-center">
        <p className="text-4xl font-bold">
          {safeScore}
        </p>

        <p className="text-xs text-slate-500">
          / 100
        </p>
      </div>
    </div>
  );
}


function BreakdownCard({
  label,
  value,
}: {
  label: string;
  value: number;
}) {
  return (
    <div className="rounded-2xl border border-white/5 bg-black/10 p-4">
      <div className="flex items-center justify-between">
        <p className="text-xs text-slate-500">
          {label}
        </p>

        <p className="text-sm font-semibold">
          {value}%
        </p>
      </div>

      <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/5">
        <div
          className="h-full rounded-full bg-gradient-to-r from-violet-500 to-cyan-400"
          style={{
            width: `${Math.max(
              0,
              Math.min(
                100,
                value,
              ),
            )}%`,
          }}
        />
      </div>
    </div>
  );
}


function AdviceCard({
  title,
  items,
  icon: Icon,
  accent,
}: {
  title: string;
  items: string[];
  icon: typeof Lightbulb;
  accent:
    | 'amber'
    | 'violet'
    | 'green'
    | 'red';
}) {
  const styles = {
    amber:
      'text-amber-300 border-amber-400/10 bg-amber-400/[0.025]',
    violet:
      'text-violet-300 border-violet-400/10 bg-violet-400/[0.025]',
    green:
      'text-emerald-400 border-emerald-400/10 bg-emerald-400/[0.025]',
    red:
      'text-red-400 border-red-400/10 bg-red-400/[0.025]',
  };

  return (
    <div
      className={`rounded-[24px] border p-6 ${styles[accent]}`}
    >
      <div className="flex items-center gap-2">
        <Icon className="h-5 w-5" />

        <h3 className="font-semibold text-white">
          {title}
        </h3>
      </div>

      <div className="mt-5 space-y-3">
        {items.length ? (
          items.map(
            (
              item,
              index,
            ) => (
              <div
                key={`${item}-${index}`}
                className="flex items-start gap-3 rounded-xl border border-white/5 bg-black/10 px-4 py-3"
              >
                <span className="mt-0.5 text-xs font-semibold text-slate-600">
                  {String(
                    index + 1,
                  ).padStart(
                    2,
                    '0',
                  )}
                </span>

                <p className="text-xs leading-5 text-slate-400">
                  {item}
                </p>
              </div>
            ),
          )
        ) : (
          <p className="text-xs text-slate-600">
            Nothing reported.
          </p>
        )}
      </div>
    </div>
  );
}