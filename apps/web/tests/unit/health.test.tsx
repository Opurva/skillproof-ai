import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { HealthStatusCard } from '@/features/health/HealthStatusCard';

describe('HealthStatusCard', () => {
  it('renders the label and healthy status', () => {
    render(<HealthStatusCard label="Backend" status="healthy" />);

    expect(screen.getByText('Backend')).toBeInTheDocument();
    expect(screen.getByText('healthy')).toBeInTheDocument();
  });

  it('renders unhealthy status with detail text', () => {
    render(<HealthStatusCard label="Database" status="unhealthy" detail="Connection refused" />);

    expect(screen.getByText('unhealthy')).toBeInTheDocument();
    expect(screen.getByText('Connection refused')).toBeInTheDocument();
  });

  it('exposes a stable test id derived from the label', () => {
    render(<HealthStatusCard label="Redis" status="healthy" />);

    expect(screen.getByTestId('health-card-redis')).toBeInTheDocument();
  });
});
