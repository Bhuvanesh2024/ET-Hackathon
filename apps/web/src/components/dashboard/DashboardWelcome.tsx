'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';

/**
 * Empty-state coaching banner shown after the "Skip & explore" CTA on the
 * onboarding root page (WS-A2). Triggered by `?welcome=1`.
 *
 * The banner explains the three highest-leverage next steps an operator can
 * take from a cold dashboard, then self-clears the querystring so a refresh
 * doesn't re-trigger it. We deliberately keep this lightweight — WS-F5 owns
 * the deep empty-state polish for every list view.
 */
export function DashboardWelcome() {
  const router = useRouter();
  const params = useSearchParams();
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (params?.get('welcome') === '1') setOpen(true);
  }, [params]);

  const dismiss = () => {
    setOpen(false);
    if (typeof window !== 'undefined') {
      const url = new URL(window.location.href);
      url.searchParams.delete('welcome');
      router.replace(`${url.pathname}${url.search ? `?${url.searchParams.toString()}` : ''}`);
    }
  };

  if (!open) return null;

  return (
    <section
      role="region"
      aria-label="Welcome to CNI Resilience Platform"
      data-testid="dashboard-welcome"
      className="rounded-2xl border border-velvet-border-strong/40 bg-gradient-to-br from-velvet-sapphire/20 via-velvet-surface-base/80 to-velvet-ruby/15 p-6 shadow-glow-sapphire-sm backdrop-blur-md velvet-root"
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-velvet-sapphire-soft">
            CNI Cyber Resilience Console (India Sector)
          </p>
          <h2 className="mt-1.5 text-lg font-bold text-velvet-content-primary">
            Defending critical national institutions against low-and-slow APT campaigns and ransomware threats.
          </h2>
        </div>
        <button
          type="button"
          onClick={dismiss}
          aria-label="Dismiss welcome message"
          className="rounded-lg p-1.5 text-velvet-content-tertiary transition hover:bg-velvet-surface-overlay hover:text-velvet-content-primary"
        >
          <svg viewBox="0 0 20 20" className="h-4 w-4" fill="currentColor" aria-hidden="true">
            <path d="M6.28 5.22a.75.75 0 011.06 0L10 7.88l2.66-2.66a.75.75 0 111.06 1.06L11.06 8.94l2.66 2.66a.75.75 0 11-1.06 1.06L10 10l-2.66 2.66a.75.75 0 11-1.06-1.06l2.66-2.66-2.66-2.66a.75.75 0 010-1.06z" />
          </svg>
        </button>
      </div>

      <ul className="mt-4 grid gap-3 sm:grid-cols-3">
        <Tip
          step="1"
          title="Baseline EOL Infrastructure"
          body="Deploy the Behavioral Anomaly Engine (UEBA) to baseline old systems and expose infiltration behaviors."
          cta={{ label: 'Explore UEBA engine →', href: '/dashboards/soc-insights' }}
        />
        <Tip
          step="2"
          title="Prioritise Vulnerabilities"
          body="Correlate asset logs against the CISA KEV catalog to rank patches by real-world threat actors."
          cta={{ label: 'Review Vulnerability queue →', href: '/threat-intel' }}
        />
        <Tip
          step="3"
          title="Orchestrate Containment"
          body="Review playbooks to isolate endpoints, block IPs, and protect infrastructure within minutes."
          cta={{ label: 'Open SOAR playbooks →', href: '/playbooks' }}
        />
      </ul>
    </section>
  );
}

function Tip({
  step,
  title,
  body,
  cta,
}: {
  step: string;
  title: string;
  body: string;
  cta: { label: string; href: string };
}) {
  return (
    <li className="rounded-xl border border-velvet-border bg-velvet-surface-raised/40 p-5 shadow-sm hover:scale-[1.01] hover:border-velvet-border-strong/60 transition-all duration-300">
      <div className="flex items-center gap-2.5">
        <span className="inline-flex h-6 w-6 items-center justify-center rounded-full bg-velvet-sapphire/40 text-xs font-bold text-velvet-sapphire-soft">
          {step}
        </span>
        <h3 className="text-sm font-bold text-velvet-content-primary">{title}</h3>
      </div>
      <p className="mt-2.5 text-xs leading-relaxed text-velvet-content-secondary">{body}</p>
      <Link href={cta.href} className="mt-3.5 inline-block text-xs font-bold text-velvet-sapphire-soft hover:text-velvet-sapphire-softer hover:underline transition">
        {cta.label}
      </Link>
    </li>
  );
}
