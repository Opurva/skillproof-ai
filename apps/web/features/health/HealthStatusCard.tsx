import { cn } from '@/lib/utils';

interface HealthStatusCardProps {
  label: string;
  status: 'healthy' | 'unhealthy' | 'unknown';
  detail?: string;
}

const statusStyles: Record<HealthStatusCardProps['status'], string> = {
  healthy: 'bg-green-50 text-green-700 border-green-200',
  unhealthy: 'bg-red-50 text-red-700 border-red-200',
  unknown: 'bg-slate-50 text-slate-600 border-slate-200',
};

const statusDot: Record<HealthStatusCardProps['status'], string> = {
  healthy: 'bg-green-500',
  unhealthy: 'bg-red-500',
  unknown: 'bg-slate-400',
};

export function HealthStatusCard({ label, status, detail }: HealthStatusCardProps) {
  return (
    <div
      className={cn(
        'flex items-center justify-between rounded-lg border px-4 py-3 shadow-sm',
        statusStyles[status],
      )}
      data-testid={`health-card-${label.toLowerCase()}`}
    >
      <div className="flex items-center gap-3">
        <span className={cn('h-2.5 w-2.5 rounded-full', statusDot[status])} aria-hidden="true" />
        <span className="font-medium">{label}</span>
      </div>
      <div className="text-right">
        <div className="text-sm font-semibold capitalize">{status}</div>
        {detail ? <div className="text-xs opacity-70">{detail}</div> : null}
      </div>
    </div>
  );
}
