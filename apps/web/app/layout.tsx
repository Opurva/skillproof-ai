import type { Metadata } from 'next';
import { AppQueryProvider } from '@/components/providers/app-query-provider';
import './globals.css';

export const metadata: Metadata = {
  title: 'SkillProof AI',
  description: 'Evidence-based learning, portfolio and interview intelligence platform.',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <AppQueryProvider>{children}</AppQueryProvider>
      </body>
    </html>
  );
}
