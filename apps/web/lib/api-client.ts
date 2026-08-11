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

export async function apiClient<TResponse>(
  path: string,
  init?: RequestInit,
): Promise<TResponse> {
  const isFormData = init?.body instanceof FormData;

  const headers = new Headers(init?.headers);

  if (!isFormData && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(
    `${env.NEXT_PUBLIC_API_BASE_URL}${path}`,
    {
      ...init,
      headers,
    },
  );

  if (!response.ok) {
    let message = `Request to ${path} failed with status ${response.status}`;
    let code: string | undefined;

    try {
      const errorBody = (await response.json()) as {
        error?: {
          message?: string;
          code?: string;
        };
        detail?: string;
      };

      message =
        errorBody.error?.message ??
        errorBody.detail ??
        message;

      code = errorBody.error?.code;
    } catch {
      // Non-JSON error response.
    }

    throw new ApiError(
      message,
      response.status,
      code,
    );
  }

  if (response.status === 204) {
    return undefined as TResponse;
  }

  return (await response.json()) as TResponse;
}