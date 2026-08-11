import { apiClient } from '@/lib/api-client';
import { getAccessToken } from '@/features/auth/auth-storage';

import type {
  GitHubEvidence,
} from './evidence-types';

export async function analyzeGitHubEvidence(
  resumeId: string,
): Promise<GitHubEvidence> {
  const token = getAccessToken();

  return apiClient<GitHubEvidence>(
    '/api/v1/evidence/github/analyze',
    {
      method: 'POST',
      headers: token
        ? {
            Authorization: `Bearer ${token}`,
          }
        : {},
      body: JSON.stringify({
        resume_id: resumeId,
      }),
    },
  );
}