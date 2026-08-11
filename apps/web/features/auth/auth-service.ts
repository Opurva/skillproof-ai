import { apiClient } from '@/lib/api-client';
import {
  clearAccessToken,
  getAuthHeaders,
  setAccessToken,
} from '@/features/auth/auth-storage';

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload {
  email: string;
  password: string;
  full_name: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: 'bearer';
  expires_in: number;
}

export interface UserRead {
  id: string;
  email: string;
  username: string;
  full_name: string;

  bio: string | null;
  location: string | null;
  linkedin_url: string | null;
  website_url: string | null;
  avatar_url: string | null;
  github_username: string | null;

  is_active: boolean;
  is_verified: boolean;
  role: string;
  plan: string;

  last_login: string | null;
  created_at: string;
  updated_at: string;
}

export async function login(
  payload: LoginPayload,
): Promise<TokenResponse> {
  const response =
    await apiClient<TokenResponse>(
      '/api/v1/auth/login',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
    );

  setAccessToken(
    response.access_token,
  );

  return response;
}

export async function register(
  payload: RegisterPayload,
): Promise<UserRead> {
  return apiClient<UserRead>(
    '/api/v1/auth/register',
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
  );
}

export async function getCurrentUser(): Promise<UserRead> {
  return apiClient<UserRead>(
    '/api/v1/users/me',
    {
      headers: getAuthHeaders(),
    },
  );
}

export function logout(): void {
  clearAccessToken();
}