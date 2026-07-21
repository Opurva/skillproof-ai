import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

/**
 * Merges Tailwind class names safely, resolving conflicting utility
 * classes (e.g. `p-2` vs `p-4`) in favor of the later one. Standard
 * shadcn/ui helper — used by every generated shadcn component.
 */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}
