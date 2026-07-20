'use client';

import { useSyncExternalStore, type ReactNode } from 'react';

interface ClientOnlyProps {
  children: ReactNode;
  fallback?: ReactNode;
}

const emptySubscribe = () => () => {};

/**
 * Renders children only after the component has mounted on the client.
 *
 * Use for subtrees that depend on browser-only values (localStorage, real-time
 * relative timestamps, window measurements). The server and the first client
 * paint both render `fallback`, so React hydration matches and we avoid
 * minified error #418/#421.
 */
export function ClientOnly({ children, fallback = null }: ClientOnlyProps) {
  const mounted = useSyncExternalStore(
    emptySubscribe,
    () => true,
    () => false
  );

  if (!mounted) {
    return <>{fallback}</>;
  }

  return <>{children}</>;
}

