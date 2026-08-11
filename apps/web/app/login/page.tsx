'use client';

import {
  ArrowRight,
  Eye,
  EyeOff,
  Loader2,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import Link from 'next/link';
import {
  useRouter,
  useSearchParams,
} from 'next/navigation';
import {
  FormEvent,
  useState,
} from 'react';

import {
  login,
} from '@/features/auth/auth-service';
import { ApiError } from '@/lib/api-client';

export default function LoginPage() {
  const router = useRouter();
  const searchParams =
    useSearchParams();

  const justRegistered =
    searchParams.get('registered') ===
    '1';

  const [email, setEmail] =
    useState('');
  const [password, setPassword] =
    useState('');
  const [showPassword, setShowPassword] =
    useState(false);
  const [loading, setLoading] =
    useState(false);
  const [error, setError] =
    useState<string | null>(null);

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setLoading(true);
    setError(null);

    try {
      await login({
        email,
        password,
      });

      router.push('/dashboard');
    } catch (caughtError) {
      if (caughtError instanceof ApiError) {
        setError(caughtError.message);
      } else {
        setError(
          'Unable to sign in. Please try again.',
        );
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#070910] px-5 py-12 text-white">
      <div className="pointer-events-none absolute -left-40 top-[-150px] h-[500px] w-[500px] rounded-full bg-violet-600/15 blur-[140px]" />
      <div className="pointer-events-none absolute bottom-[-200px] right-[-100px] h-[500px] w-[500px] rounded-full bg-cyan-400/10 blur-[150px]" />

      <div className="relative grid w-full max-w-5xl overflow-hidden rounded-[32px] border border-white/10 bg-[#0c0e17]/90 shadow-2xl shadow-black/40 backdrop-blur-xl lg:grid-cols-[1.05fr_0.95fr]">
        <section className="hidden border-r border-white/8 bg-gradient-to-br from-violet-500/10 via-transparent to-cyan-400/5 p-10 lg:flex lg:flex-col lg:justify-between">
          <div>
            <Brand />

            <div className="mt-24 max-w-md">
              <div className="inline-flex items-center gap-2 rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-1.5 text-xs text-violet-300">
                <Sparkles className="h-3.5 w-3.5" />
                Evidence-based intelligence
              </div>

              <h1 className="mt-6 text-4xl font-semibold leading-tight tracking-[-0.04em]">
                Your skills should be
                <span className="bg-gradient-to-r from-violet-400 to-cyan-300 bg-clip-text text-transparent">
                  {' '}
                  proven, not just claimed.
                </span>
              </h1>

              <p className="mt-5 text-sm leading-7 text-slate-400">
                SkillProof analyzes your
                resume, career readiness,
                and real GitHub evidence
                to build an explainable
                professional profile.
              </p>
            </div>
          </div>

          <p className="text-xs text-slate-600">
            Resume Intelligence · Career
            Readiness · GitHub Evidence
          </p>
        </section>

        <section className="p-6 sm:p-10 lg:p-12">
          <div className="lg:hidden">
            <Brand />
          </div>

          <div className="mx-auto mt-10 max-w-sm lg:mt-12">
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-violet-400">
              Welcome back
            </p>

            <h2 className="mt-3 text-3xl font-semibold tracking-tight">
              Sign in to SkillProof
            </h2>

            <p className="mt-2 text-sm text-slate-500">
              Continue your evidence-based
              career analysis.
            </p>

            {justRegistered && (
              <div className="mt-6 rounded-xl border border-emerald-400/20 bg-emerald-400/5 px-4 py-3 text-sm text-emerald-300">
                Account created successfully.
                You can sign in now.
              </div>
            )}

            {error && (
              <div className="mt-6 rounded-xl border border-red-400/20 bg-red-400/5 px-4 py-3 text-sm text-red-300">
                {error}
              </div>
            )}

            <form
              onSubmit={handleSubmit}
              className="mt-7 space-y-5"
            >
              <div>
                <label
                  htmlFor="email"
                  className="mb-2 block text-xs font-medium text-slate-400"
                >
                  Email address
                </label>

                <input
                  id="email"
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(event) =>
                    setEmail(
                      event.target.value,
                    )
                  }
                  placeholder="you@example.com"
                  className="w-full rounded-xl border border-white/10 bg-white/[0.035] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-700 focus:border-violet-400/50 focus:ring-2 focus:ring-violet-500/10"
                />
              </div>

              <div>
                <label
                  htmlFor="password"
                  className="mb-2 block text-xs font-medium text-slate-400"
                >
                  Password
                </label>

                <div className="relative">
                  <input
                    id="password"
                    type={
                      showPassword
                        ? 'text'
                        : 'password'
                    }
                    required
                    autoComplete="current-password"
                    value={password}
                    onChange={(event) =>
                      setPassword(
                        event.target.value,
                      )
                    }
                    placeholder="Enter your password"
                    className="w-full rounded-xl border border-white/10 bg-white/[0.035] px-4 py-3 pr-11 text-sm text-white outline-none transition placeholder:text-slate-700 focus:border-violet-400/50 focus:ring-2 focus:ring-violet-500/10"
                  />

                  <button
                    type="button"
                    onClick={() =>
                      setShowPassword(
                        (current) =>
                          !current,
                      )
                    }
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-600 transition hover:text-slate-300"
                  >
                    {showPassword ? (
                      <EyeOff className="h-4 w-4" />
                    ) : (
                      <Eye className="h-4 w-4" />
                    )}
                  </button>
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-cyan-500 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-500/15 transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Signing in...
                  </>
                ) : (
                  <>
                    Sign in
                    <ArrowRight className="h-4 w-4" />
                  </>
                )}
              </button>
            </form>

            <p className="mt-7 text-center text-sm text-slate-500">
              New to SkillProof?{' '}
              <Link
                href="/register"
                className="font-medium text-violet-400 hover:text-violet-300"
              >
                Create account
              </Link>
            </p>
          </div>
        </section>
      </div>
    </main>
  );
}

function Brand() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400 shadow-lg shadow-violet-500/20">
        <ShieldCheck className="h-5 w-5" />
      </div>

      <div>
        <p className="font-semibold">
          SkillProof
        </p>
        <p className="text-[9px] font-semibold uppercase tracking-[0.2em] text-violet-400">
          AI Intelligence
        </p>
      </div>
    </div>
  );
}