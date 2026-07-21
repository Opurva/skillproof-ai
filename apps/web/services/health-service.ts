import { apiClient } from '@/lib/api-client';
import type { HealthResponse, ReadinessResponse } from '@/types/health';

export function fetchHealth(): Promise<HealthResponse> {
  return apiClient<HealthResponse>('/api/v1/health');
}

export function fetchReadiness(): Promise<ReadinessResponse> {
  return apiClient<ReadinessResponse>('/api/v1/readiness');
}
