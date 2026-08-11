'use client';

import {
  ArrowLeft,
  BrainCircuit,
  CheckCircle2,
  Github,
  Lightbulb,
  Loader2,
  ShieldCheck,
  Sparkles,
  Target,
  TriangleAlert,
} from 'lucide-react';

import Link from 'next/link';
import { useRouter } from 'next/navigation';

import {
  useEffect,
  useState,
} from 'react';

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


export default function CareerMentorPage() {
  const router = useRouter();

  const [resume, setResume] =
    useState<ResumeSummary | null>(null);

  const [career, setCareer] =
    useState<CareerAnalysis | null>(null);

  const [evidence, setEvidence] =
    useState<GitHubEvidence | null>(null);

  const [loading, setLoading] =
    useState(true);


  useEffect(() => {
    if (!getAccessToken()) {
      router.replace('/login');
      return;
    }

    async function loadMentor() {
      try {
        const resumes =
          await getResumes();

        const latest =
          [...resumes].sort(
            (a, b) =>
              new Date(
                b.created_at,
              ).getTime() -
              new Date(
                a.created_at,
              ).getTime(),
          )[0];

        if (!latest) {
          return;
        }

        setResume(latest);

        const [
          careerResult,
          evidenceResult,
        ] = await Promise.all([
          analyzeCareer(
            latest.id,
            'Data Analyst',
          ).catch(() => null),

          analyzeGitHubEvidence(
            latest.id,
          ).catch(() => null),
        ]);

        setCareer(careerResult);
        setEvidence(evidenceResult);
      } finally {
        setLoading(false);
      }
    }

    void loadMentor();
  }, [router]);


  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#070910] text-white">
        <Loader2 className="h-8 w-8 animate-spin text-violet-400" />
      </main>
    );
  }


  const priorities =
    buildPriorities(
      career,
      evidence,
    );


  return (
    <main className="min-h-screen bg-[#070910] text-white">
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -left-40 -top-40 h-[500px] w-[500px] rounded-full bg-violet-600/10 blur-[140px]" />
      </div>


      <header className="relative border-b border-white/10">
        <div className="mx-auto flex h-20 max-w-[1300px] items-center gap-4 px-6">
          <Link
            href="/dashboard"
            className="rounded-xl border border-white/10 p-2.5 text-slate-400"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>

          <BrainCircuit className="h-5 w-5 text-violet-400" />

          <div>
            <h1 className="font-semibold">
              AI Career Mentor
            </h1>

            <p className="text-xs text-slate-500">
              Personalized evidence-driven guidance
            </p>
          </div>
        </div>
      </header>


      <div className="relative mx-auto max-w-[1200px] px-6 py-10">
        <section className="rounded-[30px] border border-violet-400/15 bg-gradient-to-br from-violet-500/10 via-white/[0.025] to-cyan-400/5 p-8 md:p-10">
          <div className="inline-flex items-center gap-2 rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-1.5 text-xs text-violet-300">
            <Sparkles className="h-3.5 w-3.5" />
            SkillProof Mentor
          </div>

          <h2 className="mt-5 max-w-3xl text-3xl font-semibold tracking-tight md:text-4xl">
            Your next move should be based on
            <span className="bg-gradient-to-r from-violet-400 to-cyan-300 bg-clip-text text-transparent">
              {' '}
              evidence, not guesswork.
            </span>
          </h2>

          <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-400">
            This mentor combines your latest
            resume quality, target-role readiness
            and public GitHub evidence to prioritize
            what will improve your profile most.
          </p>
        </section>


        {!resume ? (
          <div className="mt-6 rounded-[24px] border border-white/10 bg-white/[0.025] p-8 text-center">
            <p className="text-slate-400">
              Upload a resume first to generate
              career guidance.
            </p>

            <Link
              href="/resume-intelligence"
              className="mt-5 inline-block rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-slate-950"
            >
              Analyze Resume
            </Link>
          </div>
        ) : (
          <>
            <section className="mt-6 grid gap-4 md:grid-cols-3">
              <MetricCard
                icon={ShieldCheck}
                label="Resume Quality"
                value={`${resume.ats_score}/100`}
              />

              <MetricCard
                icon={Target}
                label="Career Readiness"
                value={
                  career
                    ? `${career.readiness_score}/100`
                    : '--'
                }
              />

              <MetricCard
                icon={Github}
                label="GitHub Evidence"
                value={
                  evidence
                    ? `${evidence.overall_evidence_score}/100`
                    : '--'
                }
              />
            </section>


            <section className="mt-6 rounded-[24px] border border-white/10 bg-white/[0.025] p-6">
              <div className="flex items-center gap-2">
                <Lightbulb className="h-5 w-5 text-amber-300" />

                <h3 className="font-semibold">
                  Highest-Impact Priorities
                </h3>
              </div>

              <div className="mt-6 space-y-3">
                {priorities.map(
                  (
                    priority,
                    index,
                  ) => (
                    <div
                      key={priority}
                      className="flex items-start gap-4 rounded-2xl border border-white/5 bg-black/10 p-4"
                    >
                      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-violet-400/10 text-xs font-semibold text-violet-300">
                        {index + 1}
                      </div>

                      <p className="pt-1 text-sm leading-6 text-slate-300">
                        {priority}
                      </p>
                    </div>
                  ),
                )}
              </div>
            </section>


            <section className="mt-6 grid gap-5 lg:grid-cols-2">
              <div className="rounded-[24px] border border-emerald-400/10 bg-emerald-400/[0.025] p-6">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-5 w-5 text-emerald-400" />

                  <h3 className="font-semibold">
                    What You Already Prove
                  </h3>
                </div>

                <div className="mt-5 flex flex-wrap gap-2">
                  {(evidence?.strong_skills ?? [])
                    .map((skill) => (
                      <span
                        key={skill}
                        className="rounded-xl bg-emerald-400/[0.07] px-3 py-2 text-xs text-emerald-200"
                      >
                        {skill}
                      </span>
                    ))}
                </div>
              </div>


              <div className="rounded-[24px] border border-amber-400/10 bg-amber-400/[0.025] p-6">
                <div className="flex items-center gap-2">
                  <TriangleAlert className="h-5 w-5 text-amber-300" />

                  <h3 className="font-semibold">
                    Where Evidence Is Weak
                  </h3>
                </div>

                <div className="mt-5 flex flex-wrap gap-2">
                  {(evidence?.evidence_gaps ?? [])
                    .slice(0, 8)
                    .map((skill) => (
                      <span
                        key={skill}
                        className="rounded-xl bg-amber-400/[0.07] px-3 py-2 text-xs text-amber-200"
                      >
                        {skill}
                      </span>
                    ))}
                </div>
              </div>
            </section>
          </>
        )}
      </div>
    </main>
  );
}


function buildPriorities(
  career: CareerAnalysis | null,
  evidence: GitHubEvidence | null,
): string[] {
  const results: string[] = [];

  if (career) {
    results.push(
      ...career.next_steps,
    );

    results.push(
      ...career.recommendations,
    );
  }

  if (
    evidence &&
    evidence.evidence_gaps.length > 0
  ) {
    results.push(
      `Strengthen public project evidence for ${evidence.evidence_gaps
        .slice(0, 3)
        .join(', ')} by documenting real usage in repository READMEs and source code.`,
    );
  }

  if (
    evidence &&
    evidence.overall_evidence_score < 60
  ) {
    results.push(
      'Focus on improving evidence quality rather than adding more skills to the resume. A smaller set of strongly demonstrated skills is more credible.',
    );
  }

  return Array.from(
    new Set(results),
  ).slice(0, 5);
}


function MetricCard({
  icon: Icon,
  label,
  value,
}: {
  icon: typeof ShieldCheck;
  label: string;
  value: string;
}) {
  return (
    <div className="rounded-[22px] border border-white/10 bg-white/[0.025] p-5">
      <Icon className="h-5 w-5 text-violet-400" />

      <p className="mt-4 text-xs text-slate-500">
        {label}
      </p>

      <p className="mt-1 text-2xl font-semibold">
        {value}
      </p>
    </div>
  );
}