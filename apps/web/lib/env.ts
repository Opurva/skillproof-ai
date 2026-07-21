import { z } from 'zod';

/**
 * Validates the environment variables the frontend actually needs at
 * runtime. Fails fast at import time (server startup / build) rather
 * than surfacing a confusing runtime error deep inside a component when
 * a required env var is missing or malformed.
 */
const envSchema = z.object({
  NEXT_PUBLIC_API_BASE_URL: z
    .string()
    .url({ message: 'NEXT_PUBLIC_API_BASE_URL must be a valid URL, e.g. http://localhost:8000' }),
});

function loadEnv() {
  const parsed = envSchema.safeParse({
    NEXT_PUBLIC_API_BASE_URL: process.env.NEXT_PUBLIC_API_BASE_URL,
  });

  if (!parsed.success) {
    const issues = parsed.error.issues.map((issue) => `${issue.path.join('.')}: ${issue.message}`);
    throw new Error(`Invalid environment configuration:\n${issues.join('\n')}`);
  }

  return parsed.data;
}

export const env = loadEnv();
