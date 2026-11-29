import { useState } from "react";
import PostFeed from "../components/PostFeed";
import { Badge, Card, CardHeader, EmptyState, ErrorState, Loading, PageHeader } from "../components/ui";
import { NEED } from "../lib/format";
import { useApi } from "../lib/hooks";

interface Needs { by_type: Record<string, { count: number; critical: number }>; locations: string[]; matrix: Record<string, Record<string, number>>; total_need_mentions: number }

export default function NeedsPage() {
  const { data, error, loading, reload } = useApi<Needs>("/api/stats/needs");
  const [sel, setSel] = useState<string>("all");
  const types = Object.keys(data?.by_type ?? {}).sort((a, b) => data!.by_type[b].count - data!.by_type[a].count);
  const max = Math.max(1, ...types.flatMap((t) => Object.values(data?.matrix[t] ?? {})));
  return (
    <>
      <PageHeader title="Emergency Needs" description="What people are asking for, grouped by resource and place. Counts include only active rescue requests (irrelevant posts and duplicates are excluded)." />
      {loading && !data ? <Loading /> : error ? <ErrorState message={error} onRetry={reload} /> : !types.length ? <EmptyState title="No needs identified yet" text="Needs appear when rescue requests mention food, water, medicine, shelter, rescue, boats and similar resources." /> : (
        <>
          <div className="mb-5 grid grid-cols-2 gap-3 md:grid-cols-5">
            {types.map((t) => (
              <button key={t} onClick={() => setSel(sel === t ? "all" : t)} className={`rounded-xl border p-4 text-left transition ${sel === t ? "border-navy-600 bg-navy-900 text-white shadow-lg" : "border-line bg-white hover:border-slate-300"}`}>
                <div className={`text-xs font-medium ${sel === t ? "text-slate-300" : "text-muted"}`}>{NEED[t] ?? t}</div>
                <div className="mt-1 text-2xl font-semibold tabular-nums">{data!.by_type[t].count}</div>
                <div className="mt-1">{data!.by_type[t].critical > 0 ? <Badge className={sel === t ? "bg-red-500/20 text-red-200" : "bg-red-50 text-red-700"}>{data!.by_type[t].critical} critical</Badge> : <span className="text-[11px] text-muted">none critical</span>}</div>
              </button>
            ))}
          </div>
          <Card className="mb-5">
            <CardHeader title="Needs by location" subtitle="Number of rescue requests mentioning each need — darker = more requests" />
            <div className="overflow-x-auto">
              <table className="w-full min-w-[700px] border-separate border-spacing-1 text-xs">
                <thead><tr><th className="w-44 text-left font-medium text-muted" />{data!.locations.map((l) => <th key={l} className="px-1 pb-1 text-center font-medium text-muted"><div className="mx-auto max-w-[80px] truncate" title={l}>{l}</div></th>)}</tr></thead>
                <tbody>
                  {types.map((t) => (
                    <tr key={t}><td className="pr-2 text-sm font-medium">{NEED[t] ?? t}</td>
                      {data!.locations.map((l) => {
                        const v = data!.matrix[t]?.[l] ?? 0;
                        return <td key={l} className="h-9 rounded-md text-center font-semibold tabular-nums" style={{ background: v ? `rgba(220,38,38,${0.12 + 0.75 * (v / max)})` : "#f4f6fa", color: v / max > 0.55 ? "#fff" : v ? "#7f1d1d" : "#cbd5e1" }}>{v || "·"}</td>;
                      })}</tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
      <h2 className="mb-3 text-base font-semibold">{sel === "all" ? "All requests with identified needs" : `Requests needing: ${NEED[sel] ?? sel}`}</h2>
      <PostFeed key={sel} fixed={{ category: "rescue_request" }} initial={{ need: sel, sort: "urgency" }} show={["urgency", "disaster_type", "verification", "language", "need", "simulated"]} />
    </>
  );
}
