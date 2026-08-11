import { apiClient } from '@/lib/api-client';
import { getAccessToken } from '@/features/auth/auth-storage';

import type {
  GitHubConnectionStatus,
  GitHubRepository,
  GitHubSyncResponse,
} from './github-types';

function authHeaders(): HeadersInit {
  const token = getAccessToken();

  return token
    ? {
        Authorization: `Bearer ${token}`,
      }
    : {};
}

export async function getGitHubStatus(): Promise<
  GitHubConnectionStatus
> {
  return apiClient<GitHubConnectionStatus>(
    '/api/v1/github/status',
    {
      headers: authHeaders(),
    },
  );
}

export async function connectGitHub(
  username: string,
): Promise<GitHubSyncResponse> {
  return apiClient<GitHubSyncResponse>(
    '/api/v1/github/connect',
    {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({
        username,
      }),
    },
  );
}

export async function syncGitHub(): Promise<
  GitHubSyncResponse
> {
  return apiClient<GitHubSyncResponse>(
    '/api/v1/github/sync',
    {
      method: 'POST',
      headers: authHeaders(),
    },
  );
}

export async function getGitHubRepositories(): Promise<
  GitHubRepository[]
> {
  return apiClient<GitHubRepository[]>(
    '/api/v1/github/repositories',
    {
      headers: authHeaders(),
    },
  );
}

export async function disconnectGitHub(): Promise<void> {
  await apiClient<void>(
    '/api/v1/github/disconnect',
    {
      method: 'DELETE',
      headers: authHeaders(),
    },
  );
}