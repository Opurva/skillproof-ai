'use client';

import { HealthStatusCard } from '@/features/health/HealthStatusCard';
import { useHealth, useReadiness } from '@/features/health/useReadiness';

export default function HealthPage() {
  const health = useHealth();
  const readiness = useReadiness();

  const backendReachable = health.isSuccess;
  const databaseStatus = readiness.data?.dependencies.find((d) => d.name === 'postgresql')?.status;
  const redisStatus = readiness.data?.dependencies.find((d) => d.name === 'redis')?.status;
  const version = health.data?.version ?? readiness.data?.version;

  return (
    <main className="mx-auto flex min-h-screen max-w-xl flex-col gap-6 px-6 py-16">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">System Status</h1>
        <p className="text-sm text-muted-foreground">
          Live status of SkillProof AI's core services. Refreshes automatically every 10 seconds.
        </p>
      </div>

      <div className="flex flex-col gap-3">
        <HealthStatusCard label="Frontend" status="healthy" detail="Rendering this page" />
        <HealthStatusCard
          label="Backend"
          status={
            health.isLoading ? 'unknown' : backendReachable ? 'healthy' : 'unhealthy'
          }
          detail={health.isError ? 'Unreachable' : undefined}
        />
        <HealthStatusCard
          label="Database"
          status={databaseStatus ?? (readiness.isLoading ? 'unknown' : 'unhealthy')}
        />
        <HealthStatusCard
          label="Redis"
          status={redisStatus ?? (readiness.isLoading ? 'unknown' : 'unhealthy')}
        />
      </div>

      <div className="text-xs text-muted-foreground">
        Application version: <span className="font-mono">{version ?? 'unknown'}</span>
      </div>
    </main>
  );
}
