import { ApiError, apiClient } from '@/lib/api-client';
import { env } from '@/lib/env';
import { getAccessToken } from '@/features/auth/auth-storage';

import type {
  ResumeRead,
  ResumeSummary,
} from './resume-types';

function requireAccessToken(): string {
  const token = getAccessToken();

  if (!token) {
    throw new ApiError(
      'You must be logged in to continue.',
      401,
      'UNAUTHORIZED',
    );
  }

  return token;
}

export async function uploadResume(
  file: File,
): Promise<ResumeRead> {
  const token = requireAccessToken();

  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(
    `${env.NEXT_PUBLIC_API_BASE_URL}/api/v1/resumes/upload`,
    {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: formData,
    },
  );

  if (!response.ok) {
    let message = `Resume upload failed with status ${response.status}`;
    let code: string | undefined;

    try {
      const body = (await response.json()) as {
        error?: {
          message?: string;
          code?: string;
        };
        detail?: string;
      };

      message =
        body.error?.message ??
        body.detail ??
        message;

      code = body.error?.code;
    } catch {
      // Keep generic fallback.
    }

    throw new ApiError(
      message,
      response.status,
      code,
    );
  }

  return (await response.json()) as ResumeRead;
}

export async function getResumes(): Promise<
  ResumeSummary[]
> {
  const token = requireAccessToken();

  return apiClient<ResumeSummary[]>(
    '/api/v1/resumes',
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    },
  );
}

export async function getResume(
  resumeId: string,
): Promise<ResumeRead> {
  const token = requireAccessToken();

  return apiClient<ResumeRead>(
    `/api/v1/resumes/${resumeId}`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    },
  );
}

export async function deleteResume(
  resumeId: string,
): Promise<void> {
  const token = requireAccessToken();

  const response = await fetch(
    `${env.NEXT_PUBLIC_API_BASE_URL}/api/v1/resumes/${resumeId}`,
    {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    },
  );

  if (!response.ok) {
    let message = 'Unable to delete resume.';

    try {
      const body = (await response.json()) as {
        error?: {
          message?: string;
        };
      };

      message =
        body.error?.message ?? message;
    } catch {
      // Keep fallback.
    }

    throw new ApiError(
      message,
      response.status,
    );
  }
}