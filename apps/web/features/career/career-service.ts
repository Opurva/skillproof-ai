import { apiClient } from '@/lib/api-client';
import { getAccessToken } from '@/features/auth/auth-storage';

import type {
  CareerAnalysis,
  CareerRole,
} from './career-types';

function authHeaders(): HeadersInit {
  const token = getAccessToken();

  return token
    ? {
        Authorization: `Bearer ${token}`,
      }
    : {};
}

export async function getCareerRoles(): Promise<
  CareerRole[]
> {
  return apiClient<CareerRole[]>(
    '/api/v1/career/roles',
    {
      headers: authHeaders(),
    },
  );
}

export async function analyzeCareer(
  resumeId: string,
  targetRole: string,
): Promise<CareerAnalysis> {
  return apiClient<CareerAnalysis>(
    '/api/v1/career/analyze',
    {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({
        resume_id: resumeId,
        target_role: targetRole,
      }),
    },
  );
}