import { QueryClient } from '@tanstack/react-query';

/**
 * Creates a fresh QueryClient. Kept as a factory (rather than a shared
 * singleton) so the Next.js App Router provider can construct one per
 * request on the server and reuse a stable instance on the client via
 * useState — the standard TanStack Query + App Router pattern.
 */
export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 30_000,
        retry: 1,
        refetchOnWindowFocus: false,
      },
    },
  });
}
