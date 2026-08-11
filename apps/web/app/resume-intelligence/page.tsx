'use client';

import {
  AlertTriangle,
  ArrowLeft,
  Award,
  CheckCircle2,
  FileCheck2,
  FileText,
  Gauge,
  Lightbulb,
  Loader2,
  ShieldCheck,
  Sparkles,
  Target,
  UploadCloud,
  XCircle,
} from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import {
  ChangeEvent,
  DragEvent,
  useEffect,
  useRef,
  useState,
} from 'react';

import { ApiError } from '@/lib/api-client';
import { getAccessToken } from '@/features/auth/auth-storage';
import {
  getResumes,
  uploadResume,
} from '@/features/resume/resume-service';
import type {
  ResumeSummary,
} from '@/features/resume/resume-types';

const MAX_FILE_SIZE = 5 * 1024 * 1024;

export default function ResumeIntelligencePage() {
  const router = useRouter();
  const fileInputRef =
    useRef<HTMLInputElement>(null);

  const [selectedFile, setSelectedFile] =
    useState<File | null>(null);

  const [analysis, setAnalysis] =
    useState<ResumeSummary | null>(null);

  const [isUploading, setIsUploading] =
    useState(false);

  const [isLoadingPrevious, setIsLoadingPrevious] =
    useState(true);

  const [isDragging, setIsDragging] =
    useState(false);

  const [error, setError] =
    useState<string | null>(null);

  useEffect(() => {
    if (!getAccessToken()) {
      router.replace('/login');
      return;
    }

    async function loadLatestResume() {
      try {
        const resumes = await getResumes();

        if (resumes.length > 0) {
            const latest = [...resumes].sort(
                (a, b) =>
                new Date(b.created_at).getTime() -
                new Date(a.created_at).getTime(),
            )[0];

            if (latest) {
                setAnalysis(latest);
            }
            }
      } catch (err) {
        if (
          err instanceof ApiError &&
          err.status === 401
        ) {
          router.replace('/login');
        }
      } finally {
        setIsLoadingPrevious(false);
      }
    }

    void loadLatestResume();
  }, [router]);

  function validateFile(file: File): boolean {
    setError(null);

    const extension =
      file.name.split('.').pop()?.toLowerCase();

    if (
      extension !== 'pdf' &&
      extension !== 'docx'
    ) {
      setError(
        'Only PDF and DOCX resumes are supported.',
      );
      return false;
    }

    if (file.size > MAX_FILE_SIZE) {
      setError(
        'Resume must be smaller than 5 MB.',
      );
      return false;
    }

    return true;
  }

  function chooseFile(file: File) {
    if (!validateFile(file)) {
      setSelectedFile(null);
      return;
    }

    setSelectedFile(file);
  }

  function handleFileChange(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    const file = event.target.files?.[0];

    if (file) {
      chooseFile(file);
    }
  }

  function handleDrop(
    event: DragEvent<HTMLDivElement>,
  ) {
    event.preventDefault();
    setIsDragging(false);

    const file =
      event.dataTransfer.files?.[0];

    if (file) {
      chooseFile(file);
    }
  }

  async function handleAnalyze() {
    if (!selectedFile) {
      setError(
        'Choose a resume before starting analysis.',
      );
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      const result =
        await uploadResume(selectedFile);

      setAnalysis(result);
      setSelectedFile(null);

      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 401) {
          router.replace('/login');
          return;
        }

        setError(err.message);
      } else {
        setError(
          'Something went wrong while analyzing the resume.',
        );
      }
    } finally {
      setIsUploading(false);
    }
  }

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
                <ShieldCheck className="h-5 w-5 text-violet-400" />

                <h1 className="font-semibold">
                  Resume Intelligence
                </h1>
              </div>

              <p className="mt-1 text-xs text-slate-500">
                AI-powered resume evidence analysis
              </p>
            </div>
          </div>

          <div className="hidden items-center gap-2 rounded-full border border-violet-400/20 bg-violet-400/5 px-3 py-1.5 text-xs text-violet-300 sm:flex">
            <Sparkles className="h-3.5 w-3.5" />
            SkillProof Engine
          </div>
        </div>
      </header>

      <div className="relative mx-auto max-w-[1400px] px-6 py-10">
        <section className="mx-auto max-w-3xl text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500/20 to-cyan-400/10">
            <FileText className="h-7 w-7 text-violet-300" />
          </div>

          <h2 className="mt-5 text-3xl font-semibold tracking-tight md:text-4xl">
            Turn your resume into
            <span className="bg-gradient-to-r from-violet-400 to-cyan-300 bg-clip-text text-transparent">
              {' '}
              measurable evidence.
            </span>
          </h2>

          <p className="mx-auto mt-4 max-w-2xl text-sm leading-6 text-slate-400">
            Upload your resume and SkillProof
            will evaluate ATS quality, detected
            skills, strengths, weaknesses and
            actionable improvements.
          </p>
        </section>

        <section className="mx-auto mt-10 max-w-4xl">
          <div
            onDragOver={(event) => {
              event.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() =>
              setIsDragging(false)
            }
            onDrop={handleDrop}
            className={`rounded-[28px] border-2 border-dashed p-8 transition md:p-12 ${
              isDragging
                ? 'border-violet-400 bg-violet-400/10'
                : 'border-white/10 bg-white/[0.025]'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx"
              onChange={handleFileChange}
              className="hidden"
            />

            <div className="text-center">
              <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl border border-violet-400/20 bg-violet-400/10">
                <UploadCloud className="h-7 w-7 text-violet-300" />
              </div>

              {selectedFile ? (
                <>
                  <p className="mt-5 font-medium text-white">
                    {selectedFile.name}
                  </p>

                  <p className="mt-1 text-xs text-slate-500">
                    {formatBytes(
                      selectedFile.size,
                    )}
                  </p>
                </>
              ) : (
                <>
                  <p className="mt-5 font-medium">
                    Drop your resume here
                  </p>

                  <p className="mt-2 text-sm text-slate-500">
                    PDF or DOCX · Maximum 5 MB
                  </p>
                </>
              )}

              <div className="mt-6 flex flex-wrap justify-center gap-3">
                <button
                  type="button"
                  onClick={() =>
                    fileInputRef.current?.click()
                  }
                  disabled={isUploading}
                  className="rounded-xl border border-white/10 bg-white/[0.05] px-5 py-2.5 text-sm font-medium transition hover:bg-white/[0.09] disabled:opacity-50"
                >
                  Choose file
                </button>

                {selectedFile && (
                  <button
                    type="button"
                    onClick={() =>
                      void handleAnalyze()
                    }
                    disabled={isUploading}
                    className="inline-flex items-center gap-2 rounded-xl bg-white px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {isUploading ? (
                      <>
                        <Loader2 className="h-4 w-4 animate-spin" />
                        Analyzing...
                      </>
                    ) : (
                      <>
                        <Sparkles className="h-4 w-4" />
                        Analyze Resume
                      </>
                    )}
                  </button>
                )}
              </div>
            </div>
          </div>

          {error && (
            <div className="mt-4 flex items-start gap-3 rounded-xl border border-red-400/20 bg-red-400/5 p-4 text-sm text-red-300">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}
        </section>

        {isLoadingPrevious ? (
          <div className="mt-12 flex justify-center">
            <Loader2 className="h-6 w-6 animate-spin text-violet-400" />
          </div>
        ) : analysis ? (
          <ResumeResults
            resume={analysis}
          />
        ) : (
          <section className="mx-auto mt-12 max-w-4xl rounded-[24px] border border-white/8 bg-white/[0.02] p-8 text-center">
            <Gauge className="mx-auto h-8 w-8 text-slate-600" />

            <p className="mt-4 text-sm text-slate-400">
              No resume analysis yet.
            </p>

            <p className="mt-1 text-xs text-slate-600">
              Upload your first resume to
              generate your SkillProof
              intelligence.
            </p>
          </section>
        )}
      </div>
    </main>
  );
}

function ResumeResults({
  resume,
}: {
  resume: ResumeSummary;
}) {
  return (
    <section className="mt-12">
      <div className="mb-5 flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
        <div>
          <div className="flex items-center gap-2">
            <FileCheck2 className="h-5 w-5 text-emerald-400" />

            <h2 className="text-xl font-semibold">
              Resume Intelligence Report
            </h2>
          </div>

          <p className="mt-1 text-xs text-slate-500">
            {resume.filename} ·{' '}
            {resume.word_count} words
          </p>
        </div>

        <span className="text-xs text-slate-600">
          Analyzed{' '}
          {new Date(
            resume.created_at,
          ).toLocaleDateString()}
        </span>
      </div>

      <div className="grid gap-5 lg:grid-cols-[300px_1fr]">
        <div className="rounded-[24px] border border-violet-400/15 bg-gradient-to-b from-violet-400/[0.07] to-transparent p-6">
          <div className="flex items-center gap-2 text-sm text-slate-400">
            <Gauge className="h-4 w-4 text-violet-400" />
            ATS Score
          </div>

          <div className="mt-7 flex justify-center">
            <ScoreCircle
              score={resume.ats_score}
            />
          </div>

          <p className="mt-6 text-center text-sm font-medium text-white">
            {getScoreLabel(
              resume.ats_score,
            )}
          </p>

          <p className="mt-2 text-center text-xs leading-5 text-slate-500">
            Based on resume structure,
            content and detected information.
          </p>
        </div>

        <div className="rounded-[24px] border border-white/10 bg-white/[0.025] p-6">
          <div className="flex items-center gap-2">
            <Target className="h-5 w-5 text-cyan-400" />

            <h3 className="font-semibold">
              Detected Skills
            </h3>
          </div>

          {resume.skills.length > 0 ? (
            <div className="mt-5 flex flex-wrap gap-2">
              {resume.skills.map(
                (skill) => (
                  <span
                    key={skill}
                    className="rounded-xl border border-cyan-400/10 bg-cyan-400/[0.06] px-3 py-2 text-xs font-medium text-cyan-200"
                  >
                    {skill}
                  </span>
                ),
              )}
            </div>
          ) : (
            <p className="mt-5 text-sm text-slate-500">
              No recognizable skills were
              detected.
            </p>
          )}

          <div className="mt-7 grid grid-cols-2 gap-3 md:grid-cols-3">
            <Metric
              label="Words"
              value={String(
                resume.word_count,
              )}
            />

            <Metric
              label="Skills"
              value={String(
                resume.skills.length,
              )}
            />

            <Metric
              label="File"
              value={resume.file_type.toUpperCase()}
            />
          </div>
        </div>
      </div>

      <div className="mt-5 grid gap-5 lg:grid-cols-3">
        <InsightCard
          title="Strengths"
          icon={CheckCircle2}
          items={resume.strengths}
          variant="positive"
        />

        <InsightCard
          title="Weaknesses"
          icon={XCircle}
          items={resume.weaknesses}
          variant="negative"
        />

        <InsightCard
          title="AI Suggestions"
          icon={Lightbulb}
          items={resume.suggestions}
          variant="suggestion"
        />
      </div>

      <div className="mt-5 rounded-[24px] border border-white/10 bg-white/[0.025] p-6">
        <div className="flex items-center gap-2">
          <Award className="h-5 w-5 text-violet-400" />

          <h3 className="font-semibold">
            Section Analysis
          </h3>
        </div>

        <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {Object.entries(
            resume.section_scores,
          ).map(([section, value]) => (
            <Metric
              key={section}
              label={formatLabel(section)}
              value={formatSectionValue(
                value,
              )}
            />
          ))}
        </div>
      </div>
    </section>
  );
}

function ScoreCircle({
  score,
}: {
  score: number;
}) {
  const normalized = Math.max(
    0,
    Math.min(100, score),
  );

  const radius = 62;
  const circumference =
    2 * Math.PI * radius;

  const offset =
    circumference -
    (normalized / 100) *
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
          stroke="url(#atsGradient)"
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={
            circumference
          }
          strokeDashoffset={offset}
        />

        <defs>
          <linearGradient
            id="atsGradient"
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
          {normalized}
        </p>

        <p className="text-xs text-slate-500">
          / 100
        </p>
      </div>
    </div>
  );
}

function InsightCard({
  title,
  items,
  icon: Icon,
  variant,
}: {
  title: string;
  items: string[];
  icon: typeof CheckCircle2;
  variant:
    | 'positive'
    | 'negative'
    | 'suggestion';
}) {
  const variants = {
    positive: {
      icon: 'text-emerald-400',
      background:
        'bg-emerald-400/[0.025]',
      border:
        'border-emerald-400/10',
    },
    negative: {
      icon: 'text-red-400',
      background:
        'bg-red-400/[0.025]',
      border:
        'border-red-400/10',
    },
    suggestion: {
      icon: 'text-amber-300',
      background:
        'bg-amber-400/[0.025]',
      border:
        'border-amber-400/10',
    },
  };

  const style = variants[variant];

  return (
    <div
      className={`rounded-[24px] border p-5 ${style.background} ${style.border}`}
    >
      <div className="flex items-center gap-2">
        <Icon
          className={`h-5 w-5 ${style.icon}`}
        />

        <h3 className="font-semibold">
          {title}
        </h3>
      </div>

      <div className="mt-5 space-y-3">
        {items.length > 0 ? (
          items.map((item, index) => (
            <div
              key={`${item}-${index}`}
              className="flex items-start gap-2 text-xs leading-5 text-slate-400"
            >
              <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-slate-500" />
              {item}
            </div>
          ))
        ) : (
          <p className="text-xs text-slate-600">
            Nothing reported.
          </p>
        )}
      </div>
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
    <div className="rounded-xl border border-white/5 bg-black/10 p-3">
      <p className="text-[11px] text-slate-600">
        {label}
      </p>

      <p className="mt-1 truncate text-sm font-semibold text-slate-200">
        {value}
      </p>
    </div>
  );
}

function formatBytes(
  bytes: number,
): string {
  if (bytes < 1024) {
    return `${bytes} B`;
  }

  if (bytes < 1024 * 1024) {
    return `${(
      bytes / 1024
    ).toFixed(1)} KB`;
  }

  return `${(
    bytes /
    (1024 * 1024)
  ).toFixed(1)} MB`;
}

function formatLabel(
  value: string,
): string {
  return value
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (letter) =>
      letter.toUpperCase(),
    );
}

function formatSectionValue(
  value: unknown,
): string {
  if (
    typeof value === 'number' ||
    typeof value === 'string'
  ) {
    return String(value);
  }

  if (typeof value === 'boolean') {
    return value ? 'Yes' : 'No';
  }

  return 'Analyzed';
}

function getScoreLabel(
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

  return 'Major improvements needed';
}