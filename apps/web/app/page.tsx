import Link from 'next/link';

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col items-center justify-center gap-6 px-6 text-center">
      <h1 className="text-3xl font-bold tracking-tight">SkillProof AI</h1>
      <p className="text-muted-foreground">
        Module 0 foundation is running. Product intelligence features arrive in later modules.
      </p>
      <Link
        href="/health"
        className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow hover:opacity-90"
      >
        View system status
      </Link>
    </main>
  );
}
