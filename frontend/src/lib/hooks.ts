import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError } from "./api";
import { useLiveRefresh } from "./live";

let refreshSeconds = 15;
export const setRefreshSeconds = (n: number) => { refreshSeconds = n; };

export interface ApiState<T> { data: T | null; error: string | null; loading: boolean; reload: () => void; refreshing: boolean }

/** GET `path` and refetch when it changes, when the backend pushes a live event, or on the poll interval. */
export function useApi<T>(path: string | null, opts: { pollSeconds?: number; live?: boolean } = {}): ApiState<T> {
  const { live = true } = opts;
  const pollSeconds = opts.pollSeconds ?? (live ? refreshSeconds : 0);
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [tick, setTick] = useState(0);
  const first = useRef(true);

  useEffect(() => {
    if (!path) return;
    const ctrl = new AbortController();
    if (first.current) setLoading(true); else setRefreshing(true);
    api<T>(path, { signal: ctrl.signal })
      .then((d) => { setData(d); setError(null); })
      .catch((e) => { if ((e as Error).name !== "AbortError") setError(e instanceof ApiError ? e.message : String(e)); })
      .finally(() => { if (!ctrl.signal.aborted) { setLoading(false); setRefreshing(false); first.current = false; } });
    return () => ctrl.abort();
  }, [path, tick]);

  useEffect(() => { first.current = true; setData(null); }, [path === null]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!pollSeconds) return;
    const id = setInterval(() => setTick((t) => t + 1), pollSeconds * 1000);
    return () => clearInterval(id);
  }, [pollSeconds]);
  useLiveRefresh(() => { if (live) setTick((t) => t + 1); });
  const reload = useCallback(() => setTick((t) => t + 1), []);
  return { data, error, loading, reload, refreshing };
}

export function useDebounced<T>(value: T, ms = 350): T {
  const [v, setV] = useState(value);
  useEffect(() => { const t = setTimeout(() => setV(value), ms); return () => clearTimeout(t); }, [value, ms]);
  return v;
}
