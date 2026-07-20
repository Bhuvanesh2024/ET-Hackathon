'use client';

/**
 * Advanced Data Explorer (Phase C1).
 *
 * One investigation surface across the populated event lake, identity
 * (effective permissions), config/graph and threat intel — so an analyst
 * answers "who touched this, with what access, and is the IP known-bad?"
 * without context-switching between four tools or a separate SIEM.
 *
 * It builds on the existing primitives shipped earlier in the roadmap:
 *   - the ClickHouse event lake (`/api/v1/lake/sql` + `/lake/schema`, Phase A1),
 *   - the natural-language query translator (`/api/v1/nl-query/translate`),
 *   - identity effective-permissions and threat-intel deep links.
 *
 * The first surface (Events) is fully interactive here: type a question in
 * plain English, we translate it to SQL against the lake, run it, and render a
 * BI-like table. A raw-SQL escape hatch is always available. The other sources
 * are presented as one-click pivots into their dedicated surfaces, keeping this
 * a single entry point without duplicating those workbenches.
 */

import { useCallback, useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import { clsx } from 'clsx';
import {
  lakeApi,
  nlQueryApi,
  type LakeQueryResponse,
} from '@/lib/api';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Skeleton } from '@/components/ui/Skeleton';

// ─── Sources ──────────────────────────────────────────────────────────────────

type SourceId = 'events' | 'identity' | 'graph' | 'intel';

interface SourceDef {
  id: SourceId;
  label: string;
  description: string;
  /** Sources other than `events` deep-link into their dedicated surface. */
  pivotHref?: string;
}

const SOURCES: SourceDef[] = [
  {
    id: 'events',
    label: 'Events (lake)',
    description: 'Query the ClickHouse event lake in plain English or SQL.',
  },
  {
    id: 'identity',
    label: 'Identity',
    description: 'Effective permissions for a principal across your IdPs and clouds.',
    pivotHref: '/identity',
  },
  {
    id: 'graph',
    label: 'Config / Graph',
    description: 'Walk the entity graph and cloud posture.',
    pivotHref: '/graph',
  },
  {
    id: 'intel',
    label: 'Threat intel',
    description: 'Look up an IOC across your enabled feeds.',
    pivotHref: '/detection',
  },
];

const EXAMPLE_QUESTIONS = [
  'Show critical events in the last 24 hours',
  'Count events by connector type today',
  'Which users triggered the most alerts this week',
];

// ─── View ───────────────────────────────────────────────────────────────────

export function ExploreView() {
  const [source, setSource] = useState<SourceId>('events');

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-6 p-6">
      <header className="flex flex-col gap-1">
        <h1 className="text-2xl font-semibold text-fg-primary">Data Explorer</h1>
        <p className="text-sm text-fg-muted">
          One investigation surface across events, identity, config and intel — no SIEM context-switch.
        </p>
      </header>

      <nav aria-label="Explorer sources" className="flex flex-wrap gap-2">
        {SOURCES.map((s) => (
          <button
            key={s.id}
            type="button"
            aria-pressed={source === s.id}
            onClick={() => setSource(s.id)}
            className={clsx(
              'rounded-lg px-3 py-2 text-sm font-medium border transition-colors',
              source === s.id
                ? 'border-blue-500 bg-blue-500/10 text-blue-600 dark:text-blue-300'
                : 'border-surface-border bg-surface-subtle/60 text-fg-secondary hover:border-brand-500 hover:text-fg-primary'
            )}
          >
            {s.label}
          </button>
        ))}
      </nav>

      {source === 'events' ? (
        <EventsExplorer />
      ) : (
        <PivotCard source={SOURCES.find((s) => s.id === source)!} />
      )}
    </div>
  );
}

function PivotCard({ source }: { source: SourceDef }) {
  return (
    <div className="rounded-xl border border-surface-border bg-surface-card p-6">
      <h2 className="text-lg font-medium text-fg-primary">{source.label}</h2>
      <p className="mt-1 text-sm text-fg-muted">{source.description}</p>
      {source.pivotHref ? (
        <a
          href={source.pivotHref}
          className="mt-4 inline-block rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-500 transition-colors"
        >
          Open {source.label}
        </a>
      ) : null}
    </div>
  );
}

// ─── Events explorer (interactive) ────────────────────────────────────────────

function EventsExplorer() {
  const [question, setQuestion] = useState('');
  const [sql, setSql] = useState('SELECT event_time, severity, connector_type, user_name\nFROM raw_events\nORDER BY event_time DESC\nLIMIT 100');
  const [result, setResult] = useState<LakeQueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [translating, setTranslating] = useState(false);
  const [running, setRunning] = useState(false);

  const runSql = useCallback(async (query: string) => {
    setRunning(true);
    setError(null);
    try {
      const res = await lakeApi.sql({ sql: query, row_cap: 100 });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Query failed');
      setResult(null);
    } finally {
      setRunning(false);
    }
  }, []);

  const translateAndRun = useCallback(
    async (q: string) => {
      const trimmed = q.trim();
      if (!trimmed) return;
      setTranslating(true);
      setError(null);
      try {
        const res = await nlQueryApi.translate({ question: trimmed });
        // The lake speaks SQL; the translator returns an ES|QL/SPL/KQL triple
        // plus, for lake questions, a SQL rendering we surface in the editor.
        const generated = res.esql?.trim() || sql;
        setSql(generated);
        await runSql(generated);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Translation failed');
        toast.error('Could not translate that question');
      } finally {
        setTranslating(false);
      }
    },
    [runSql, sql],
  );

  return (
    <div className="flex flex-col gap-4">
      <form
        className="flex flex-col gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          void translateAndRun(question);
        }}
      >
        <label htmlFor="explore-nl" className="text-sm font-medium text-fg-secondary">
          Ask in plain English
        </label>
        <div className="flex gap-2">
          <input
            id="explore-nl"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. show critical events in the last 24 hours"
            className="flex-1 rounded-lg border border-surface-border bg-surface-card px-3 py-2 text-sm text-fg-primary placeholder:text-fg-subtle/50 focus:outline-none focus:border-brand-500/50"
          />
          <button
            type="submit"
            disabled={translating || running}
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-500 disabled:opacity-50 transition-colors"
          >
            {translating ? 'Translating…' : 'Ask'}
          </button>
        </div>
        <div className="flex flex-wrap gap-2">
          {EXAMPLE_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => {
                setQuestion(q);
                void translateAndRun(q);
              }}
              className="rounded-full border border-surface-border px-3 py-1 text-xs text-fg-secondary hover:border-brand-500 hover:text-fg-primary transition-colors"
            >
              {q}
            </button>
          ))}
        </div>
      </form>

      <div className="flex flex-col gap-2">
        <label htmlFor="explore-sql" className="text-sm font-medium text-fg-secondary">
          SQL
        </label>
        <textarea
          id="explore-sql"
          value={sql}
          onChange={(e) => setSql(e.target.value)}
          rows={5}
          spellCheck={false}
          className="w-full rounded-lg border border-surface-border bg-surface-raised p-3 font-mono text-xs text-fg-primary focus:outline-none focus:border-brand-500/50"
        />
        <div>
          <button
            type="button"
            disabled={running}
            onClick={() => void runSql(sql)}
            className="rounded-lg bg-surface-subtle border border-surface-border px-4 py-2 text-sm font-medium text-fg-secondary hover:bg-surface-hover disabled:opacity-50 transition-colors"
          >
            {running ? 'Running…' : 'Run query'}
          </button>
        </div>
      </div>

      <ResultsPanel result={result} error={error} loading={running} onRetry={() => void runSql(sql)} />
    </div>
  );
}

function ResultsPanel({
  result,
  error,
  loading,
  onRetry,
}: {
  result: LakeQueryResponse | null;
  error: string | null;
  loading: boolean;
  onRetry: () => void;
}) {
  const rows = useMemo(() => result?.rows ?? [], [result]);

  if (loading && !result) {
    return <Skeleton className="h-48 w-full rounded-lg" />;
  }
  if (error) {
    return <ErrorState title="Query failed" description={error} onRetry={onRetry} />;
  }
  if (!result) {
    return (
      <EmptyState
        title="Run a query to explore your data"
        description="Ask a question above or write SQL against the event lake."
      />
    );
  }
  if (rows.length === 0) {
    return <EmptyState title="No rows" description="The query ran but returned no rows." />;
  }

  return (
    <div className="flex flex-col gap-2">
      <p className="text-xs text-fg-subtle" aria-live="polite">
        {result.row_count} row{result.row_count === 1 ? '' : 's'} · {result.elapsed_ms}ms · tables:{' '}
        {result.referenced_tables.join(', ') || '—'}
      </p>
      <div className="overflow-x-auto rounded-lg border border-surface-border bg-surface-card">
        <table className="min-w-full divide-y divide-surface-divider text-left text-xs">
          <thead className="bg-surface-subtle">
            <tr>
              {result.columns.map((col) => (
                <th key={col} scope="col" className="px-3 py-2 font-medium text-fg-secondary">
                  {col}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-divider">
            {rows.map((row, ri) => (
              <tr key={ri} className="hover:bg-surface-hover/30">
                {row.map((cell, ci) => (
                  <td key={ci} className="px-3 py-2 font-mono text-fg-primary">
                    {formatCell(cell)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function formatCell(cell: unknown): string {
  if (cell === null || cell === undefined) return '—';
  if (typeof cell === 'object') return JSON.stringify(cell);
  return String(cell);
}
