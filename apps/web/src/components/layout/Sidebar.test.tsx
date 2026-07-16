import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';

// Mock Next.js routing primitives. The Sidebar reads `usePathname` to decide
// which item is active and uses `<Link>` for navigation; for a smoke test we
// just need both to behave as plain functions/elements.
vi.mock('next/navigation', () => ({
  usePathname: () => '/dashboard',
}));

vi.mock('next/link', () => ({
  default: ({
    children,
    href,
    className,
  }: {
    children: React.ReactNode;
    href: string;
    className?: string;
  }) => (
    <a href={href} className={className}>
      {children}
    </a>
  ),
}));

import { Sidebar } from './Sidebar';

describe('Sidebar', () => {
  it('renders the AiSOC mark and the major nav sections', () => {
    render(<Sidebar />);

    // Brand
    expect(screen.getByText('Ai')).toBeInTheDocument();
    expect(screen.getByText('SOC')).toBeInTheDocument();

    // Section headings
    expect(screen.getByText('Resilience Pillars')).toBeInTheDocument();
    expect(screen.getByText('Incident Operations')).toBeInTheDocument();
  });

  it('exposes the five resilience pillars and operational entry points', () => {
    render(<Sidebar />);

    const ueba = screen.getByRole('link', { name: /1. UEBA Anomaly Engine/i });
    expect(ueba).toHaveAttribute('href', '/dashboards/soc-insights');

    const apt = screen.getByRole('link', { name: /2. APT Campaign Attribution/i });
    expect(apt).toHaveAttribute('href', '/detection/coverage');

    const soar = screen.getByRole('link', { name: /3. SOAR Orchestrator/i });
    expect(soar).toHaveAttribute('href', '/playbooks');

    const vuln = screen.getByRole('link', { name: /4. Vulnerability Prioritiser/i });
    expect(vuln).toHaveAttribute('href', '/threat-intel');

    const twin = screen.getByRole('link', { name: /5. Digital Twin Simulator/i });
    expect(twin).toHaveAttribute('href', '/explore');

    const alerts = screen.getByRole('link', { name: /Active Alerts/i });
    expect(alerts).toHaveAttribute('href', '/alerts');

    const queue = screen.getByRole('link', { name: /Investigation Queue/i });
    expect(queue).toHaveAttribute('href', '/queue');

    const cases = screen.getByRole('link', { name: /Resilience Cases/i });
    expect(cases).toHaveAttribute('href', '/cases');

    const hunt = screen.getByRole('link', { name: /Threat Hunt/i });
    expect(hunt).toHaveAttribute('href', '/hunt');

    const settings = screen.getByRole('link', { name: /Platform Settings/i });
    expect(settings).toHaveAttribute('href', '/settings');
  });

  it('renders the MIT license attribution in the footer', () => {
    render(<Sidebar />);

    const license = screen.getByRole('link', { name: /MIT License/i });
    expect(license).toHaveAttribute('href', 'https://github.com/beenuar/AiSOC');
  });
});
