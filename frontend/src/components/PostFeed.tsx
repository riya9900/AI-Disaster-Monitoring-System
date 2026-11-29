import { useEffect, useState, type ReactNode } from "react";
import { EMPTY, filtersQuery, type Filters } from "../lib/filters";
import { useApi, useDebounced } from "../lib/hooks";
import type { Post, PostList } from "../lib/types";
import FilterBar from "./FilterBar";
import PostCard from "./PostCard";
import PostDrawer from "./PostDrawer";
import { EmptyState, ErrorState, Loading, Pagination } from "./ui";

export default function PostFeed({ fixed = {}, show, initial = {}, pageSize = 20, empty, topSlot }: {
  fixed?: Record<string, string>; show: string[]; initial?: Partial<Filters>; pageSize?: number; empty?: ReactNode; topSlot?: (reload: () => void) => ReactNode;
}) {
  const [filters, setFilters] = useState<Filters>({ ...EMPTY, ...initial });
  const [offset, setOffset] = useState(0);
  const [open, setOpen] = useState<Post | null>(null);
  const debounced = useDebounced(filters.search);
  useEffect(() => setOffset(0), [filters, JSON.stringify(fixed)]);
  const path = `/api/posts${filtersQuery({ ...filters, search: debounced }, { ...fixed, limit: pageSize, offset })}`;
  const { data, error, loading, reload, refreshing } = useApi<PostList>(path);

  return (
    <>
      {topSlot?.(reload)}
      <FilterBar value={filters} onChange={setFilters} show={show as never} />
      {loading && !data ? <Loading label="Loading reports…" /> : error ? <ErrorState message={error} onRetry={reload} /> : !data?.items.length ? (
        empty ?? <EmptyState title="No reports match" text="Try clearing some filters, or load simulated events from the Live Monitoring page." />
      ) : (
        <div className={refreshing ? "opacity-80 transition" : "transition"}>
          <div className="mb-2 text-xs text-muted">{data.total.toLocaleString("en-IN")} report{data.total === 1 ? "" : "s"}</div>
          <div className="space-y-3">{data.items.map((p) => <PostCard key={p.id} post={p} onOpen={setOpen} />)}</div>
          <Pagination total={data.total} limit={data.limit} offset={data.offset} onChange={setOffset} />
        </div>
      )}
      <PostDrawer post={open} onClose={() => setOpen(null)} onChanged={() => reload()} />
    </>
  );
}
