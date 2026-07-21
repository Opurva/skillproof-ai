import { useQuery } from '@tanstack/react-query';
import { fetchHealth, fetchReadiness } from '@/services/health-service';

/**
 * Polls backend readiness every 10s so the dashboard reflects dependency
 * status without requiring a manual refresh. `fetchReadiness` never
 * throws for a degraded backend (the API always returns HTTP 200 with a
 * `status` field) — this hook only enters an error state for genuine
 * network failures (backend unreachable, DNS failure, etc.).
 */
export function useReadiness() {
  return useQuery({
    queryKey: ['readiness'],
    queryFn: fetchReadiness,
    refetchInterval: 10_000,
  });
}

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: fetchHealth,
    refetchInterval: 10_000,
  });
}
