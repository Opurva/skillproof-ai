export interface HealthResponse {
  status: 'healthy';
  service: string;
  version: string;
}

export type DependencyName = 'postgresql' | 'redis';
export type DependencyHealth = 'healthy' | 'unhealthy';

export interface DependencyStatus {
  name: DependencyName;
  status: DependencyHealth;
}

export interface ReadinessResponse {
  status: 'ready' | 'degraded';
  service: string;
  version: string;
  dependencies: DependencyStatus[];
}
