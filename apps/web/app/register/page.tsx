'use client';

import {
  ArrowRight,
  Eye,
  EyeOff,
  Loader2,
  ShieldCheck,
} from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import {
  FormEvent,
  useState,
} from 'react';

import {
  register,
} from '@/features/auth/auth-service';
import { ApiError } from '@/lib/api-client';

export default function RegisterPage() {
  const router = useRouter();

  const [fullName, setFullName] =
    useState('');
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
      await register({
        full_name: fullName,
        email,
        password,
      });

      router.push(
        '/login?registered=1',
      );
    } catch (caughtError) {
      if (caughtError instanceof ApiError) {
        setError(caughtError.message);
      } else {
        setError(
          'Unable to create account.',
        );
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#070910] px-5 py-12 text-white">
      <div className="pointer-events-none absolute left-[10%] top-[-150px] h-[500px] w-[500px] rounded-full bg-violet-600/15 blur-[140px]" />
      <div className="pointer-events-none absolute bottom-[-180px] right-[5%] h-[500px] w-[500px] rounded-full bg-cyan-400/10 blur-[150px]" />

      <div className="relative w-full max-w-md rounded-[28px] border border-white/10 bg-[#0c0e17]/90 p-7 shadow-2xl shadow-black/40 backdrop-blur-xl sm:p-10">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400">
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

        <div className="mt-9">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-violet-400">
            Create your profile
          </p>

          <h1 className="mt-3 text-3xl font-semibold tracking-tight">
            Start proving your skills.
          </h1>

          <p className="mt-2 text-sm leading-6 text-slate-500">
            Upload your resume, choose a
            target role and validate your
            claims with real project evidence.
          </p>
        </div>

        {error && (
          <div className="mt-6 rounded-xl border border-red-400/20 bg-red-400/5 px-4 py-3 text-sm text-red-300">
            {error}
          </div>
        )}

        <form
          onSubmit={handleSubmit}
          className="mt-7 space-y-5"
        >
          <Field
            label="Full name"
            value={fullName}
            onChange={setFullName}
            type="text"
            autoComplete="name"
            placeholder="Your full name"
          />

          <Field
            label="Email address"
            value={email}
            onChange={setEmail}
            type="email"
            autoComplete="email"
            placeholder="you@example.com"
          />

          <div>
            <label
              htmlFor="register-password"
              className="mb-2 block text-xs font-medium text-slate-400"
            >
              Password
            </label>

            <div className="relative">
              <input
                id="register-password"
                type={
                  showPassword
                    ? 'text'
                    : 'password'
                }
                minLength={8}
                maxLength={128}
                required
                autoComplete="new-password"
                value={password}
                onChange={(event) =>
                  setPassword(
                    event.target.value,
                  )
                }
                placeholder="Minimum 8 characters"
                className="w-full rounded-xl border border-white/10 bg-white/[0.035] px-4 py-3 pr-11 text-sm outline-none transition placeholder:text-slate-700 focus:border-violet-400/50 focus:ring-2 focus:ring-violet-500/10"
              />

              <button
                type="button"
                onClick={() =>
                  setShowPassword(
                    (current) =>
                      !current,
                  )
                }
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-600 hover:text-slate-300"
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
            disabled={loading}
            type="submit"
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-cyan-500 px-4 py-3 text-sm font-semibold shadow-lg shadow-violet-500/15 transition hover:brightness-110 disabled:opacity-60"
          >
            {loading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Creating account...
              </>
            ) : (
              <>
                Create account
                <ArrowRight className="h-4 w-4" />
              </>
            )}
          </button>
        </form>

        <p className="mt-7 text-center text-sm text-slate-500">
          Already have an account?{' '}
          <Link
            href="/login"
            className="font-medium text-violet-400 hover:text-violet-300"
          >
            Sign in
          </Link>
        </p>
      </div>
    </main>
  );
}

function Field({
  label,
  value,
  onChange,
  type,
  autoComplete,
  placeholder,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  type: string;
  autoComplete: string;
  placeholder: string;
}) {
  const id =
    label.toLowerCase().replaceAll(' ', '-');

  return (
    <div>
      <label
        htmlFor={id}
        className="mb-2 block text-xs font-medium text-slate-400"
      >
        {label}
      </label>

      <input
        id={id}
        type={type}
        required
        autoComplete={autoComplete}
        value={value}
        onChange={(event) =>
          onChange(event.target.value)
        }
        placeholder={placeholder}
        className="w-full rounded-xl border border-white/10 bg-white/[0.035] px-4 py-3 text-sm outline-none transition placeholder:text-slate-700 focus:border-violet-400/50 focus:ring-2 focus:ring-violet-500/10"
      />
    </div>
  );
}