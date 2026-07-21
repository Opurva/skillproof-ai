import { env } from '@/lib/env';

export class ApiError extends Error {
  status: number;
  code?: string;

  constructor(message: string, status: number, code?: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
  }
}

/**
 * Thin fetch wrapper shared by every service module. Centralizes the base
 * URL, JSON parsing, and error normalization so individual services
 * (health-service.ts, and later resume-service.ts, etc.) stay small.
 */
export async function apiClient<TResponse>(
  path: string,
  init?: RequestInit,
): Promise<TResponse> {
  const response = await fetch(`${env.NEXT_PUBLIC_API_BASE_URL}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
  });

  if (!response.ok) {
    let message = `Request to ${path} failed with status ${response.status}`;
    let code: string | undefined;
    try {
      const errorBody = (await response.json()) as {
        error?: { message?: string; code?: string };
      };
      message = errorBody.error?.message ?? message;
      code = errorBody.error?.code;
    } catch {
      // Response body wasn't JSON — fall back to the generic message above.
    }
    throw new ApiError(message, response.status, code);
  }

  return (await response.json()) as TResponse;
}
