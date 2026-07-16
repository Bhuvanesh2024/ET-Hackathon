'use client';

/**
 * FunnelKpiBar
 * ============
 * Six-tile KPI strip that mirrors the reference SOC console's funnel widget.
 *
 * Tiles, left to right:
 *   1. Events of Interest          (24h delta)
 *   2. Correlation Instances       (24h delta)
 *   3. Alerts Generated            (24h delta)
 *   4. Signal / Noise              (24h delta — higher is better)
 *   5. MTTD                        (24h delta — lower is better)
 *   6. Analyst Queue Depth         (24h delta — lower is better)
 *
 * Data source: `GET /api/v1/metrics/funnel?period=…` ({@link metricsApi.getFunnel}).
 * Polls every 60 s with stale-while-revalidate.
 *
 * Author: Beenu Arora <beenu@cyble.com>
 */

import useSWR from 'swr';
import { clsx } from 'clsx';
import { metricsApi, type FunnelMetrics } from '@/lib/api';

type Period = '1h' | '24h' | '7d' | '30d';

interface FunnelKpiBarProps {
  /** Time window for the funnel. Defaults to `24h` (matches DashboardView). */
  period?: Period;
  /** Override the SWR cache key — useful when multiple bars coexist. */
  cacheKey?: string;
}

interface TileProps {
  label: string;
  value: string;
  delta: number | null;
  /**
   * When `true`, a *negative* delta is rendered green (good) and positive is red
   * (worse). When `false`, positive is green. Mirrors the reference console's
   * coloring for MTTD / Queue (lower-is-better) vs Events / Alerts.
   */
  lowerIsBetter?: boolean;
  /** Tiny note under the value (e.g. "events", "alerts/sec"). */
  unit?: string;
}

function formatNumber(n: number): string {
  if (!Number.isFinite(n)) return '—';
  if (Math.abs(n) >= 1_000_000)
    return `${(n / 1_000_000).toFixed(1).replace(/\.0$/, '')}M`;
  if (Math.abs(n) >= 1_000)
    return `${(n / 1_000).toFixed(1).replace(/\.0$/, '')}k`;
  return String(Math.round(n));
}

function formatDurationSeconds(sec: number): string {
  if (!Number.isFinite(sec) || sec < 0) return '—';
  if (sec < 60) return `${Math.round(sec)}s`;
  if (sec < 3600) return `${Math.round(sec / 60)}m`;
  return `${(sec / 3600).toFixed(1).replace(/\.0$/, '')}h`;
}

function formatPercent(ratio: number): string {
  if (!Number.isFinite(ratio)) return '—';
  return `${(ratio * 100).toFixed(1).replace(/\.0$/, '')}%`;
}

function formatDelta(delta: number | null): string {
  if (delta === null || !Number.isFinite(delta)) return '—';
  const pct = delta * 100;
  const rounded = Math.abs(pct) >= 10 ? Math.round(pct) : pct.toFixed(1);
  const sign = pct > 0 ? '+' : pct < 0 ? '−' : '';
  return `${sign}${Math.abs(Number(rounded))}%`;
}

function Tile({ label, value, delta, lowerIsBetter = false, unit }: TileProps) {
  const isGood =
    delta === null || delta === 0
      ? null
      : lowerIsBetter
        ? delta < 0
        : delta > 0;
  const deltaColor =
    isGood === null
      ? 'text-velvet-content-tertiary'
      : isGood
        ? 'text-velvet-success'
        : 'text-velvet-error';

  return (
    <div className="bg-velvet-surface-raised/40 border border-velvet-border backdrop-blur-md rounded-2xl p-4 min-w-0 hover:scale-[1.03] hover:border-velvet-border-strong/50 hover:shadow-glow-sapphire-sm transition-all duration-300">
      <p className="text-[11px] text-velvet-content-tertiary font-semibold uppercase tracking-wider truncate">
        {label}
      </p>
      <p className="text-2xl font-bold text-velvet-content-primary mt-1 tabular-nums truncate">
        {value}
      </p>
      <div className="flex items-baseline gap-2 mt-1">
        <span className={clsx('text-xs font-bold tabular-nums', deltaColor)}>
          {formatDelta(delta)}
        </span>
        {unit && <span className="text-[11px] text-velvet-content-tertiary/70 truncate">{unit}</span>}
      </div>
    </div>
  );
}

function LoadingTile({ label }: { label: string }) {
  return (
    <div className="bg-velvet-surface-raised/40 border border-velvet-border backdrop-blur-md rounded-2xl p-4 min-w-0">
      <p className="text-[11px] text-velvet-content-tertiary font-semibold uppercase tracking-wider truncate">
        {label}
      </p>
      <div className="mt-2 h-7 w-20 rounded-lg bg-velvet-surface-sunken/60 animate-pulse" />
      <div className="mt-2 h-3 w-12 rounded-lg bg-velvet-surface-sunken/40 animate-pulse" />
    </div>
  );
}

const TILE_LABELS = [
  'Events of Interest',
  'Correlation Instances',
  'Alerts Generated',
  'Signal / Noise',
  'MTTD',
  'Analyst Queue',
] as const;

export function FunnelKpiBar({
  period = '24h',
  cacheKey,
}: FunnelKpiBarProps = {}) {
  const key = cacheKey ?? `funnel-metrics:${period}`;
  const { data, error, isLoading } = useSWR<FunnelMetrics>(
    key,
    () => metricsApi.getFunnel(period),
    {
      refreshInterval: 60_000,
      revalidateOnFocus: false,
      revalidateOnMount: true,
      shouldRetryOnError: true,
      errorRetryCount: 3,
      errorRetryInterval: 4000,
    },
  );

  if (error) {
    const errorMessage =
      error instanceof Error ? error.message : String(error);
    return (
      <div className="velvet-root">
        <div className="flex items-center justify-between mb-3">
          <div>
            <h2 className="text-base font-bold text-velvet-content-primary">
              Operations Funnel
            </h2>
            <p className="text-xs text-velvet-content-tertiary mt-0.5">
              Live tenant pipeline: events → correlations → alerts
            </p>
          </div>
          <span className="text-xs text-velvet-content-tertiary">Last {period}</span>
        </div>
        <div className="rounded-2xl border border-red-950/60 bg-red-950/40 px-4 py-3 text-sm text-velvet-ruby-soft">
          <p className="font-bold">Funnel metrics unavailable</p>
          <p className="mt-1 text-xs text-velvet-ruby-soft/80">{errorMessage}</p>
          <p className="mt-1 text-xs text-velvet-ruby-soft/60">
            SWR will keep retrying every 4s; refresh the page if it persists.
          </p>
        </div>
      </div>
    );
  }

  if (isLoading || !data) {
    return (
      <div className="velvet-root">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-base font-bold text-velvet-content-primary">Operations Funnel</h2>
          <span className="text-xs text-velvet-content-tertiary">Last {period}</span>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          {TILE_LABELS.map((l) => (
            <LoadingTile key={l} label={l} />
          ))}
        </div>
      </div>
    );
  }

  const { deltas } = data;

  return (
    <div className="velvet-root">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h2 className="text-base font-bold text-velvet-content-primary">
            Operations Funnel
          </h2>
          <p className="text-xs text-velvet-content-tertiary mt-0.5">
            Live tenant pipeline: events → correlations → alerts
          </p>
        </div>
        <span className="text-xs text-velvet-content-tertiary">Last {period}</span>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        <Tile
          label="Events of Interest"
          value={formatNumber(data.events_of_interest)}
          delta={deltas.events_of_interest}
          unit="events"
        />
        <Tile
          label="Correlation Instances"
          value={formatNumber(data.correlation_instances)}
          delta={deltas.correlation_instances}
          unit="groups"
        />
        <Tile
          label="Alerts Generated"
          value={formatNumber(data.alerts_generated)}
          delta={deltas.alerts_generated}
          unit="alerts"
        />
        <Tile
          label="Signal / Noise"
          value={formatPercent(data.signal_to_noise)}
          delta={deltas.signal_to_noise}
          unit="of dispositioned"
        />
        <Tile
          label="MTTD"
          value={formatDurationSeconds(data.mttd_seconds)}
          delta={deltas.mttd_seconds}
          lowerIsBetter
          unit="to first-seen"
        />
        <Tile
          label="Analyst Queue"
          value={formatNumber(data.analyst_queue_depth)}
          delta={deltas.analyst_queue_depth}
          lowerIsBetter
          unit="open"
        />
      </div>
    </div>
  );
}

export default FunnelKpiBar;
