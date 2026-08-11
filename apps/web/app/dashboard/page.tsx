'use client';

import {
  ArrowRight,
  BadgeCheck,
  BarChart3,
  BrainCircuit,
  BriefcaseBusiness,
  CheckCircle2,
  ChevronRight,
  CircleUserRound,
  FileSearch,
  Github,
  LayoutDashboard,
  Lightbulb,
  Loader2,
  LogOut,
  Menu,
  Radar,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  TriangleAlert,
  Upload,
  X,
  Zap,
} from 'lucide-react';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

import {
  getCurrentUser,
  logout,
  type UserRead,
} from '@/features/auth/auth-service';

import {
  getAccessToken,
} from '@/features/auth/auth-storage';

import {
  analyzeCareer,
} from '@/features/career/career-service';

import type {
  CareerAnalysis,
} from '@/features/career/career-types';

import {
  analyzeGitHubEvidence,
} from '@/features/evidence/evidence-service';

import type {
  GitHubEvidence,
} from '@/features/evidence/evidence-types';

import {
  getResumes,
} from '@/features/resume/resume-service';

import type {
  ResumeSummary,
} from '@/features/resume/resume-types';

import {
  ApiError,
} from '@/lib/api-client';


const navigation = [
  {
    label: 'Dashboard',
    icon: LayoutDashboard,
    href: '/dashboard',
    active: true,
  },
  {
    label: 'Resume Intelligence',
    icon: FileSearch,
    href: '/resume-intelligence',
  },
  {
    label: 'Career Readiness',
    icon: Target,
    href: '/career-readiness',
  },
  {
    label: 'GitHub Evidence',
    icon: Github,
    href: '/github-evidence',
  },
  {
    label: 'AI Career Mentor',
    icon: BrainCircuit,
    href: '/career-mentor',
  },
  {
    label: 'Profile',
    icon: CircleUserRound,
    href: '#',
  },
];


export default function DashboardPage() {
  const router = useRouter();

  const [sidebarOpen, setSidebarOpen] =
    useState(false);

  const [currentUser, setCurrentUser] =
    useState<UserRead | null>(null);

  const [resume, setResume] =
    useState<ResumeSummary | null>(null);

  const [career, setCareer] =
    useState<CareerAnalysis | null>(null);

  const [evidence, setEvidence] =
    useState<GitHubEvidence | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [
    evidenceRefreshing,
    setEvidenceRefreshing,
  ] = useState(false);

  const [error, setError] =
    useState<string | null>(null);


  useEffect(() => {
    const token = getAccessToken();

    if (!token) {
      router.replace('/login');
      return;
    }

    async function loadDashboard() {
      try {
        setLoading(true);
        setError(null);

        const [
          user,
          resumes,
        ] = await Promise.all([
          getCurrentUser(),
          getResumes(),
        ]);

        setCurrentUser(user);

        if (resumes.length === 0) {
          return;
        }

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

        if (!latestResume) {
          return;
        }

        setResume(latestResume);

        const careerPromise =
          analyzeCareer(
            latestResume.id,
            'Data Analyst',
          ).catch((caughtError) => {
            console.error(
              'Career analysis failed:',
              caughtError,
            );

            return null;
          });

        const evidencePromise =
          analyzeGitHubEvidence(
            latestResume.id,
          ).catch((caughtError) => {
            if (
              caughtError instanceof ApiError &&
              caughtError.status === 409
            ) {
              return null;
            }

            console.error(
              'GitHub evidence analysis failed:',
              caughtError,
            );

            return null;
          });

        const [
          careerResult,
          evidenceResult,
        ] = await Promise.all([
          careerPromise,
          evidencePromise,
        ]);

        setCareer(careerResult);
        setEvidence(evidenceResult);
      } catch (caughtError) {
        if (
          caughtError instanceof ApiError &&
          caughtError.status === 401
        ) {
          logout();
          router.replace('/login');
          return;
        }

        setError(
          caughtError instanceof Error
            ? caughtError.message
            : 'Unable to load SkillProof intelligence.',
        );
      } finally {
        setLoading(false);
      }
    }

    void loadDashboard();
  }, [router]);


  async function refreshEvidence() {
    if (!resume) {
      router.push(
        '/resume-intelligence',
      );
      return;
    }

    try {
      setEvidenceRefreshing(true);
      setError(null);

      const result =
        await analyzeGitHubEvidence(
          resume.id,
        );

      setEvidence(result);
    } catch (caughtError) {
      if (
        caughtError instanceof ApiError &&
        caughtError.status === 409
      ) {
        setError(
          'Connect and synchronize GitHub before running evidence analysis.',
        );
      } else {
        setError(
          caughtError instanceof Error
            ? caughtError.message
            : 'Unable to refresh GitHub evidence.',
        );
      }
    } finally {
      setEvidenceRefreshing(false);
    }
  }


  function handleLogout() {
    logout();
    router.push('/login');
  }


  const firstName =
    currentUser?.full_name
      ?.split(' ')[0] ??
    'there';


  const initials =
    currentUser?.full_name
      ?.split(' ')
      .map((part) => part[0])
      .slice(0, 2)
      .join('')
      .toUpperCase() ??
    'SP';


  const atsScore =
    resume?.ats_score ?? 0;

  const careerScore =
    career?.readiness_score ?? 0;

  const evidenceScore =
    evidence?.overall_evidence_score ?? 0;


  const skillProofScore =
    resume && career && evidence
      ? Math.round(
          atsScore * 0.3 +
          careerScore * 0.4 +
          evidenceScore * 0.3,
        )
      : 0;


  const skillChartData =
    evidence?.skills
      .slice()
      .sort(
        (a, b) =>
          b.evidence_score -
          a.evidence_score,
      )
      .slice(0, 6)
      .map((item) => ({
        skill: shortenSkill(
          item.skill,
        ),
        claimed: 100,
        proven:
          item.evidence_score,
      })) ?? [];


  const strongSkills =
    evidence?.strong_skills ?? [];

  const evidenceGaps =
    evidence?.evidence_gaps
      .slice(0, 6) ?? [];


  const nextActions =
    career?.next_steps
      .slice(0, 3) ??
    career?.recommendations
      .slice(0, 3) ??
    [];


  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#070910] text-white">
        <div className="text-center">
          <Loader2 className="mx-auto h-8 w-8 animate-spin text-violet-400" />

          <p className="mt-4 text-sm text-slate-500">
            Building your SkillProof intelligence...
          </p>

          <p className="mt-1 text-xs text-slate-700">
            Resume + Career + GitHub Evidence
          </p>
        </div>
      </main>
    );
  }


  return (
    <main className="min-h-screen bg-[#070910] text-slate-100">
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -left-40 top-[-160px] h-[480px] w-[480px] rounded-full bg-violet-700/10 blur-[130px]" />

        <div className="absolute right-[-180px] top-[180px] h-[520px] w-[520px] rounded-full bg-cyan-500/10 blur-[150px]" />
      </div>

      {sidebarOpen && (
        <button
          aria-label="Close sidebar"
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden"
          onClick={() =>
            setSidebarOpen(false)
          }
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-[270px] flex-col border-r border-white/10 bg-[#090b13]/95 px-4 py-5 backdrop-blur-xl transition-transform duration-300 lg:translate-x-0 ${
          sidebarOpen
            ? 'translate-x-0'
            : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between px-2">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400 shadow-lg shadow-violet-500/20">
              <ShieldCheck className="h-5 w-5 text-white" />
            </div>

            <div>
              <p className="text-lg font-semibold tracking-tight">
                SkillProof
              </p>

              <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-violet-400">
                AI Intelligence
              </p>
            </div>
          </div>

          <button
            className="rounded-lg p-2 text-slate-400 hover:bg-white/5 lg:hidden"
            onClick={() =>
              setSidebarOpen(false)
            }
          >
            <X className="h-5 w-5" />
          </button>
        </div>


        <div className="mt-8 rounded-2xl border border-violet-500/20 bg-violet-500/5 p-3">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-500/15">
              <Sparkles className="h-4 w-4 text-violet-300" />
            </div>

            <div>
              <p className="text-xs text-slate-400">
                SkillProof Score
              </p>

              <p className="text-xl font-semibold">
                {skillProofScore || '--'}

                <span className="ml-1 text-xs font-normal text-slate-500">
                  / 100
                </span>
              </p>
            </div>
          </div>
        </div>


        <nav className="mt-7 space-y-1.5">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <Link
                href={item.href}
                key={item.label}
                className={`group flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm transition ${
                  item.active
                    ? 'bg-white/8 text-white shadow-sm'
                    : 'text-slate-400 hover:bg-white/5 hover:text-white'
                }`}
              >
                <Icon
                  className={`h-[18px] w-[18px] ${
                    item.active
                      ? 'text-violet-400'
                      : 'text-slate-500 group-hover:text-slate-300'
                  }`}
                />

                <span className="flex-1">
                  {item.label}
                </span>

                {item.active && (
                  <div className="h-1.5 w-1.5 rounded-full bg-violet-400" />
                )}
              </Link>
            );
          })}
        </nav>


        <div className="mt-auto">
          <div className="mb-4 rounded-2xl border border-white/8 bg-white/[0.025] p-4">
            <div className="mb-2 flex items-center gap-2">
              <Zap className="h-4 w-4 text-amber-300" />

              <span className="text-xs font-semibold text-slate-200">
                Live Intelligence
              </span>
            </div>

            <p className="text-xs leading-5 text-slate-500">
              Scores are generated from
              your real resume, target role
              and GitHub evidence.
            </p>
          </div>

          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm text-slate-500 transition hover:bg-white/5 hover:text-white"
          >
            <LogOut className="h-[18px] w-[18px]" />
            Sign out
          </button>
        </div>
      </aside>


      <section className="relative lg:ml-[270px]">
        <header className="sticky top-0 z-30 flex h-[76px] items-center justify-between border-b border-white/8 bg-[#070910]/80 px-5 backdrop-blur-xl md:px-8">
          <div className="flex items-center gap-3">
            <button
              className="rounded-xl border border-white/10 p-2 text-slate-300 lg:hidden"
              onClick={() =>
                setSidebarOpen(true)
              }
            >
              <Menu className="h-5 w-5" />
            </button>

            <div>
              <p className="text-sm font-medium text-white">
                Dashboard
              </p>

              <p className="hidden text-xs text-slate-500 sm:block">
                Evidence-based career intelligence
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/5 px-3 py-1.5 text-xs text-emerald-300 md:flex">
              <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-400" />
              Intelligence engine online
            </div>

            <div className="flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] p-1.5 pr-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-gradient-to-br from-violet-500 to-cyan-500 text-xs font-semibold">
                {initials}
              </div>

              <span className="hidden text-sm text-slate-300 sm:block">
                {firstName}
              </span>
            </div>
          </div>
        </header>


        <div className="mx-auto max-w-[1500px] px-5 py-7 md:px-8 md:py-9">
          {error && (
            <div className="mb-6 flex items-start gap-3 rounded-xl border border-amber-400/20 bg-amber-400/5 p-4 text-sm text-amber-200">
              <TriangleAlert className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}


          {!resume ? (
            <section className="rounded-[28px] border border-white/10 bg-gradient-to-br from-violet-500/10 to-cyan-500/5 p-10 text-center">
              <FileSearch className="mx-auto h-10 w-10 text-violet-400" />

              <h1 className="mt-5 text-2xl font-semibold">
                Start your SkillProof analysis
              </h1>

              <p className="mx-auto mt-3 max-w-xl text-sm leading-6 text-slate-400">
                Upload a resume first.
                SkillProof will analyze it,
                compare it with your target
                role and verify your skills
                using GitHub evidence.
              </p>

              <Link
                href="/resume-intelligence"
                className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-semibold text-slate-950"
              >
                <Upload className="h-4 w-4" />
                Upload Resume
              </Link>
            </section>
          ) : (
            <>
              <section className="relative overflow-hidden rounded-[28px] border border-white/10 bg-gradient-to-br from-violet-500/10 via-white/[0.025] to-cyan-400/5 p-6 md:p-8">
                <div className="absolute right-[-60px] top-[-90px] h-64 w-64 rounded-full bg-violet-500/10 blur-3xl" />

                <div className="relative flex flex-col justify-between gap-8 xl:flex-row xl:items-center">
                  <div className="max-w-2xl">
                    <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-1 text-xs font-medium text-violet-300">
                      <Sparkles className="h-3.5 w-3.5" />
                      Live evidence analysis
                    </div>

                    <h1 className="text-3xl font-semibold tracking-[-0.03em] md:text-4xl">
                      Good evening, {firstName}.
                    </h1>

                    <p className="mt-3 max-w-xl text-sm leading-6 text-slate-400 md:text-base">
                      Your resume scored{' '}
                      <strong className="text-white">
                        {atsScore}/100
                      </strong>.
                      {' '}SkillProof then checks
                      whether your career readiness
                      and GitHub projects support
                      those claims.
                    </p>

                    <div className="mt-6 flex flex-wrap gap-3">
                      <Link
                        href="/resume-intelligence"
                        className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-slate-950"
                      >
                        <Upload className="h-4 w-4" />
                        Analyze new resume
                      </Link>

                      <button
                        onClick={() =>
                          void refreshEvidence()
                        }
                        disabled={
                          evidenceRefreshing
                        }
                        className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.035] px-4 py-2.5 text-sm font-medium transition hover:bg-white/[0.07] disabled:opacity-60"
                      >
                        {evidenceRefreshing ? (
                          <Loader2 className="h-4 w-4 animate-spin" />
                        ) : (
                          <Github className="h-4 w-4" />
                        )}

                        Refresh GitHub evidence
                      </button>
                    </div>
                  </div>

                  <div className="flex min-w-[290px] items-center gap-5 rounded-2xl border border-white/8 bg-black/15 p-4">
                    <ScoreRing
                      score={skillProofScore}
                      label="SkillProof"
                    />

                    <div className="space-y-2">
                      <p className="text-xs uppercase tracking-[0.16em] text-slate-500">
                        Overall intelligence
                      </p>

                      <p className="text-xl font-semibold">
                        {getSkillProofLevel(
                          skillProofScore,
                        )}
                      </p>

                      <p className="max-w-[180px] text-xs leading-5 text-slate-400">
                        30% resume + 40% career
                        readiness + 30% verified
                        GitHub evidence.
                      </p>
                    </div>
                  </div>
                </div>
              </section>


              <section className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
                <ScoreCard
                  label="Resume ATS"
                  score={atsScore}
                  icon={FileSearch}
                  description={
                    getResumeLevel(
                      atsScore,
                    )
                  }
                />

                <ScoreCard
                  label="Career Readiness"
                  score={careerScore}
                  icon={BriefcaseBusiness}
                  description={
                    career?.target_role ??
                    'Not analyzed'
                  }
                  trend={
                    career?.readiness_level
                  }
                />

                <ScoreCard
                  label="GitHub Evidence"
                  score={evidenceScore}
                  icon={Github}
                  description={
                    evidence
                      ? `${evidence.proven_skills_count} of ${evidence.claimed_skills_count} proven`
                      : 'GitHub not connected'
                  }
                  warning={
                    evidenceScore < 60
                  }
                />

                <ScoreCard
                  label="SkillProof Score"
                  score={skillProofScore}
                  icon={ShieldCheck}
                  description="Evidence weighted"
                  trend="Live"
                />
              </section>


              <section
                id="github-evidence"
                className="mt-6 grid gap-6 xl:grid-cols-[1.6fr_1fr]"
              >
                <div className="rounded-[24px] border border-white/10 bg-white/[0.025] p-5 md:p-6">
                  <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
                    <div>
                      <div className="flex items-center gap-2">
                        <Radar className="h-5 w-5 text-violet-400" />

                        <h2 className="font-semibold">
                          Claimed vs Proven Skills
                        </h2>
                      </div>

                      <p className="mt-1 text-xs text-slate-500">
                        Resume claims verified
                        against your public
                        GitHub repositories
                      </p>
                    </div>

                    <div className="flex items-center gap-4 text-xs">
                      <Legend
                        color="bg-violet-500"
                        label="Claimed"
                      />

                      <Legend
                        color="bg-cyan-400"
                        label="Proven"
                      />
                    </div>
                  </div>

                  {skillChartData.length ? (
                    <div className="mt-6 h-[320px]">
                      <ResponsiveContainer
                        width="100%"
                        height="100%"
                      >
                        <BarChart
                          data={
                            skillChartData
                          }
                          layout="vertical"
                        >
                          <CartesianGrid
                            strokeDasharray="3 3"
                            horizontal={false}
                            stroke="rgba(255,255,255,0.05)"
                          />

                          <XAxis
                            type="number"
                            domain={[
                              0,
                              100,
                            ]}
                            tick={{
                              fill: '#64748b',
                              fontSize: 11,
                            }}
                            axisLine={
                              false
                            }
                            tickLine={
                              false
                            }
                          />

                          <YAxis
                            dataKey="skill"
                            type="category"
                            width={95}
                            tick={{
                              fill: '#94a3b8',
                              fontSize: 11,
                            }}
                            axisLine={
                              false
                            }
                            tickLine={
                              false
                            }
                          />

                          <Tooltip
                            cursor={{
                              fill: 'rgba(255,255,255,0.03)',
                            }}
                            contentStyle={{
                              background:
                                '#11131d',
                              border:
                                '1px solid rgba(255,255,255,0.1)',
                              borderRadius:
                                '12px',
                            }}
                          />

                          <Bar
                            dataKey="claimed"
                            fill="#8b5cf6"
                            radius={[
                              0,
                              6,
                              6,
                              0,
                            ]}
                            barSize={8}
                          />

                          <Bar
                            dataKey="proven"
                            fill="#22d3ee"
                            radius={[
                              0,
                              6,
                              6,
                              0,
                            ]}
                            barSize={8}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <EmptyState text="Connect GitHub to generate evidence comparison." />
                  )}
                </div>


                <div
                  className="rounded-[24px] border border-white/10 bg-white/[0.025] p-5 md:p-6"
                >
                  <div className="flex items-center gap-2">
                    <Target className="h-5 w-5 text-cyan-400" />

                    <h2 className="font-semibold">
                      Target Role
                    </h2>
                  </div>

                  <div className="mt-6 flex justify-center">
                    <ScoreRing
                      score={
                        careerScore
                      }
                      label="Readiness"
                    />
                  </div>

                  <div className="mt-5 text-center">
                    <p className="text-xl font-semibold">
                      {career?.target_role ??
                        'Data Analyst'}
                    </p>

                    <p className="mt-1 text-sm text-emerald-400">
                      {career?.readiness_level ??
                        'Pending'}
                    </p>
                  </div>

                  <div className="mt-6 space-y-3">
                    <MiniMetric
                      label="Essential skills"
                      value={`${career?.score_breakdown.essential_skill_coverage ?? 0}%`}
                    />

                    <MiniMetric
                      label="Bonus coverage"
                      value={`${career?.score_breakdown.bonus_skill_coverage ?? 0}%`}
                    />

                    <MiniMetric
                      label="Resume quality"
                      value={`${career?.score_breakdown.resume_quality ?? atsScore}%`}
                    />
                  </div>

                  <Link
                    href="/career-readiness"
                    className="mt-6 flex w-full items-center justify-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] py-2.5 text-sm text-slate-300 transition hover:bg-white/[0.08]"
                  >
                    Compare another role
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </section>


              <section className="mt-6 grid gap-6 xl:grid-cols-2">
                <div className="rounded-[24px] border border-emerald-400/10 bg-emerald-400/[0.025] p-5 md:p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="flex items-center gap-2">
                        <BadgeCheck className="h-5 w-5 text-emerald-400" />

                        <h2 className="font-semibold">
                          Proven Strengths
                        </h2>
                      </div>

                      <p className="mt-1 text-xs text-slate-500">
                        Skills supported by
                        real GitHub evidence
                      </p>
                    </div>

                    <span className="rounded-full border border-emerald-400/15 bg-emerald-400/10 px-2.5 py-1 text-xs text-emerald-300">
                      {evidence?.proven_skills_count ??
                        0}{' '}
                      proven
                    </span>
                  </div>

                  <div className="mt-5 flex flex-wrap gap-2">
                    {strongSkills.length ? (
                      strongSkills.map(
                        (skill) => (
                          <span
                            key={
                              skill
                            }
                            className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-400/10 bg-emerald-400/[0.06] px-3 py-2 text-xs font-medium text-emerald-200"
                          >
                            <CheckCircle2 className="h-3.5 w-3.5" />
                            {skill}
                          </span>
                        ),
                      )
                    ) : (
                      <p className="text-xs text-slate-500">
                        No strong
                        GitHub-backed
                        skills yet.
                      </p>
                    )}
                  </div>

                  {evidence?.summary && (
                    <div className="mt-6 rounded-2xl border border-white/5 bg-black/10 p-4">
                      <div className="flex items-start gap-3">
                        <TrendingUp className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />

                        <p className="text-xs leading-5 text-slate-400">
                          {
                            evidence.summary
                          }
                        </p>
                      </div>
                    </div>
                  )}
                </div>


                <div className="rounded-[24px] border border-amber-400/10 bg-amber-400/[0.02] p-5 md:p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="flex items-center gap-2">
                        <TriangleAlert className="h-5 w-5 text-amber-300" />

                        <h2 className="font-semibold">
                          Evidence Gaps
                        </h2>
                      </div>

                      <p className="mt-1 text-xs text-slate-500">
                        Claimed skills
                        needing stronger
                        public proof
                      </p>
                    </div>

                    <span className="rounded-full border border-amber-400/15 bg-amber-400/10 px-2.5 py-1 text-xs text-amber-200">
                      Improve
                    </span>
                  </div>

                  <div className="mt-5 space-y-2.5">
                    {evidenceGaps.length ? (
                      evidenceGaps.map(
                        (
                          skill,
                          index,
                        ) => (
                          <div
                            key={
                              skill
                            }
                            className="flex items-center justify-between rounded-xl border border-white/5 bg-black/10 px-4 py-3"
                          >
                            <div className="flex items-center gap-3">
                              <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-amber-400/10 text-xs font-semibold text-amber-300">
                                {index +
                                  1}
                              </div>

                              <span className="text-sm text-slate-300">
                                {
                                  skill
                                }
                              </span>
                            </div>

                            <ChevronRight className="h-4 w-4 text-slate-600" />
                          </div>
                        ),
                      )
                    ) : (
                      <p className="text-xs text-slate-500">
                        No major evidence
                        gaps detected.
                      </p>
                    )}
                  </div>
                </div>
              </section>


              <section
                id="next-actions"
                className="mt-6 rounded-[24px] border border-white/10 bg-white/[0.025] p-5 md:p-6"
              >
                <div className="flex items-center gap-2">
                  <Lightbulb className="h-5 w-5 text-amber-300" />

                  <h2 className="font-semibold">
                    Recommended Next Actions
                  </h2>
                </div>

                <p className="mt-1 text-xs text-slate-500">
                  Generated from your
                  target-role readiness
                  analysis
                </p>

                <div className="mt-5 grid gap-3 md:grid-cols-3">
                  {nextActions.length ? (
                    nextActions.map(
                      (
                        action,
                        index,
                      ) => (
                        <ActionCard
                          key={
                            action
                          }
                          number={`0${
                            index + 1
                          }`}
                          title={
                            getActionTitle(
                              action,
                            )
                          }
                          description={
                            action
                          }
                        />
                      ),
                    )
                  ) : (
                    <p className="text-sm text-slate-500">
                      Complete career
                      analysis to receive
                      personalized actions.
                    </p>
                  )}
                </div>
              </section>
            </>
          )}


          <footer className="mt-8 flex flex-col justify-between gap-2 border-t border-white/5 py-6 text-xs text-slate-600 sm:flex-row">
            <p>
              SkillProof AI · Evidence
              beats claims.
            </p>

            <div className="flex items-center gap-2">
              <BrainCircuit className="h-3.5 w-3.5" />
              Resume + Career + GitHub
              Intelligence
            </div>
          </footer>
        </div>
      </section>
    </main>
  );
}


function ScoreRing({
  score,
  label,
}: {
  score: number;
  label: string;
}) {
  const safeScore = Math.max(
    0,
    Math.min(100, score),
  );

  const radius = 64;
  const circumference =
    2 * Math.PI * radius;

  const offset =
    circumference -
    (safeScore / 100) *
      circumference;

  const size = 164;

  return (
    <div className="relative flex items-center justify-center">
      <svg
        width={size}
        height={size}
        className="-rotate-90"
        viewBox={`0 0 ${size} ${size}`}
      >
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="currentColor"
          strokeWidth={12}
          className="text-white/5"
        />

        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="url(#scoreGradient)"
          strokeWidth={12}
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
            id="scoreGradient"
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

      <div className="absolute text-center">
        <p className="text-4xl font-bold tracking-tight">
          {safeScore || '--'}
        </p>

        <p className="mt-1 text-xs text-slate-400">
          {label}
        </p>
      </div>
    </div>
  );
}


function ScoreCard({
  label,
  score,
  icon: Icon,
  description,
  trend,
  warning = false,
}: {
  label: string;
  score: number;
  icon: typeof BarChart3;
  description: string;
  trend?: string;
  warning?: boolean;
}) {
  return (
    <div className="group rounded-[22px] border border-white/10 bg-white/[0.025] p-5 transition hover:-translate-y-0.5 hover:bg-white/[0.04]">
      <div className="flex items-start justify-between">
        <div
          className={`flex h-10 w-10 items-center justify-center rounded-xl ${
            warning
              ? 'bg-amber-400/10 text-amber-300'
              : 'bg-violet-400/10 text-violet-300'
          }`}
        >
          <Icon className="h-5 w-5" />
        </div>

        {trend && (
          <span className="rounded-full bg-emerald-400/10 px-2 py-1 text-[10px] font-medium text-emerald-300">
            {trend}
          </span>
        )}
      </div>

      <div className="mt-5">
        <p className="text-xs text-slate-500">
          {label}
        </p>

        <div className="mt-1 flex items-end gap-1">
          <p className="text-3xl font-semibold">
            {score || '--'}
          </p>

          <span className="mb-1 text-xs text-slate-600">
            /100
          </span>
        </div>

        <p className="mt-2 text-xs text-slate-400">
          {description}
        </p>
      </div>

      <div className="mt-4 h-1.5 overflow-hidden rounded-full bg-white/5">
        <div
          className={`h-full rounded-full ${
            warning
              ? 'bg-gradient-to-r from-amber-400 to-orange-400'
              : 'bg-gradient-to-r from-violet-500 to-cyan-400'
          }`}
          style={{
            width: `${Math.max(
              0,
              Math.min(
                100,
                score,
              ),
            )}%`,
          }}
        />
      </div>
    </div>
  );
}


function MiniMetric({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="flex items-center justify-between rounded-xl border border-white/5 bg-black/10 px-4 py-3">
      <span className="text-xs text-slate-500">
        {label}
      </span>

      <span className="text-sm font-semibold text-slate-200">
        {value}
      </span>
    </div>
  );
}


function ActionCard({
  number,
  title,
  description,
}: {
  number: string;
  title: string;
  description: string;
}) {
  return (
    <div className="group rounded-2xl border border-white/8 bg-black/10 p-4 text-left transition hover:border-violet-400/20 hover:bg-violet-400/[0.035]">
      <div className="flex items-start justify-between">
        <span className="font-mono text-xs text-violet-400">
          {number}
        </span>

        <ArrowRight className="h-4 w-4 text-slate-600" />
      </div>

      <p className="mt-4 text-sm font-medium">
        {title}
      </p>

      <p className="mt-2 text-xs leading-5 text-slate-500">
        {description}
      </p>
    </div>
  );
}


function Legend({
  color,
  label,
}: {
  color: string;
  label: string;
}) {
  return (
    <div className="flex items-center gap-2 text-slate-400">
      <div
        className={`h-2 w-2 rounded-full ${color}`}
      />
      {label}
    </div>
  );
}


function EmptyState({
  text,
}: {
  text: string;
}) {
  return (
    <div className="flex h-[300px] items-center justify-center text-center text-sm text-slate-600">
      {text}
    </div>
  );
}


function getResumeLevel(
  score: number,
): string {
  if (score >= 85) {
    return 'Excellent resume';
  }

  if (score >= 70) {
    return 'Strong resume';
  }

  if (score >= 50) {
    return 'Needs improvement';
  }

  return 'Improve resume quality';
}


function getSkillProofLevel(
  score: number,
): string {
  if (score >= 85) {
    return 'Exceptional candidate';
  }

  if (score >= 70) {
    return 'Strong candidate';
  }

  if (score >= 55) {
    return 'Promising candidate';
  }

  return 'Building evidence';
}


function shortenSkill(
  skill: string,
): string {
  if (
    skill ===
    'Machine Learning'
  ) {
    return 'ML';
  }

  if (
    skill.length > 13
  ) {
    return `${skill.slice(
      0,
      11,
    )}…`;
  }

  return skill;
}


function getActionTitle(
  action: string,
): string {
  const words =
    action
      .replace(/[.!?]+$/, '')
      .split(' ')
      .slice(0, 5)
      .join(' ');

  return words || 'Next step';
}