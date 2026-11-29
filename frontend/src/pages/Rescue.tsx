import { useEffect, useState } from "react";
import { Download } from "lucide-react";
import FilterBar from "../components/FilterBar";
import PostDrawer from "../components/PostDrawer";
import { LocationTag } from "../components/PostCard";
import { Badge, Button, ConfidenceBar, EmptyState, ErrorState, Loading, PageHeader, Pagination, SimBadge, UrgencyBadge, useToast } from "../components/ui";
import { api } from "../lib/api";
import { useAuth } from "../lib/auth";
import { EMPTY, filtersQuery, type Filters } from "../lib/filters";
import { NEED, timeAgo, VERIFICATION } from "../lib/format";
import { useApi, useDebounced } from "../lib/hooks";
import type { Post, PostList, Verification } from "../lib/types";

export default function Rescue() {
  const [filters, setFilters] = useState<Filters>({ ...EMPTY, sort: "urgency" });
  const [offset, setOffset] = useState(0);
  const [open, setOpen] = useState<Post | null>(null);
  const { guard } = useAuth();
  const toast = useToast();
  const search = useDebounced(filters.search);
  useEffect(() => setOffset(0), [filters]);
  const { data, error, loading, reload } = useApi<PostList>(`/api/posts${filtersQuery({ ...filters, search }, { category: "rescue_request", limit: 20, offset })}`);

  const change = (p: Post, status: Verification) => {
    if (status === "verified" || status === "rejected") { toast("ok", "Open the report to record the basis for this decision."); setOpen(p); return; }
    guard(async () => {
      try { await api(`/api/posts/${p.id}/verification`, { method: "PATCH", body: { status, note: p.verification_note } }); toast("ok", `#${p.id} → ${VERIFICATION[status].label}`); reload(); }
      catch (e) { toast("error", (e as Error).message); }
    });
  };
  const exportCsv = () => {
    if (!data) return;
    const esc = (s: unknown) => `"${String(s ?? "").replace(/"/g, '""')}"`;
    const rows = [["id", "posted_at", "urgency", "location", "needs", "verification", "simulated", "text"], ...data.items.map((p) => [p.id, p.posted_at, p.urgency, p.location_name, p.needs.map((n) => n.need_type).join("|"), p.verification_status, p.is_simulated, p.text])];
    const url = URL.createObjectURL(new Blob([rows.map((r) => r.map(esc).join(",")).join("\n")], { type: "text/csv" }));
    Object.assign(document.createElement("a"), { href: url, download: "rescue-requests.csv" }).click();
    URL.revokeObjectURL(url);
  };

  return (
    <>
      <PageHeader title="Rescue Requests" description="Posts asking for rescue, evacuation, medical help or supplies, ranked by AI-assessed urgency. A request is a claim — keep it unverified until responders confirm it." actions={<Button variant="secondary" size="sm" onClick={exportCsv} disabled={!data?.items.length}><Download className="h-3.5 w-3.5" />Export this page (CSV)</Button>} />
      <FilterBar value={filters} onChange={setFilters} show={["urgency", "disaster_type", "verification", "language", "need", "simulated"]} />
      {loading && !data ? <Loading /> : error ? <ErrorState message={error} onRetry={reload} /> : !data?.items.length ? <EmptyState title="No rescue requests" text="Nothing matches the current filters." /> : (
        <>
          <div className="overflow-x-auto rounded-xl border border-line bg-white">
            <table className="w-full min-w-[900px] text-left text-sm">
              <thead className="border-b border-line bg-slate-50 text-[11px] uppercase tracking-wide text-muted">
                <tr><th className="px-4 py-3">Urgency</th><th className="px-4 py-3">Request</th><th className="px-4 py-3">Location</th><th className="px-4 py-3">Needs</th><th className="px-4 py-3">Time</th><th className="px-4 py-3">AI confidence</th><th className="px-4 py-3">Review status</th></tr>
              </thead>
              <tbody className="divide-y divide-line">
                {data.items.map((p) => (
                  <tr key={p.id} className="cursor-pointer align-top hover:bg-slate-50" onClick={() => setOpen(p)}>
                    <td className="px-4 py-3"><UrgencyBadge u={p.urgency} /></td>
                    <td className="max-w-md px-4 py-3"><div className="line-clamp-2 text-[13.5px]" lang={p.language}>{p.text}</div><div className="mt-1 flex gap-1.5">{p.is_simulated && <SimBadge />}{p.casualty_mentioned && <Badge className="bg-rose-50 text-rose-700">casualty claim · unconfirmed</Badge>}</div></td>
                    <td className="px-4 py-3 text-xs"><LocationTag post={p} /></td>
                    <td className="px-4 py-3"><div className="flex max-w-[200px] flex-wrap gap-1">{p.needs.map((n) => <Badge key={n.need_type} className="bg-slate-100 text-slate-700">{NEED[n.need_type] ?? n.need_type}</Badge>)}</div></td>
                    <td className="whitespace-nowrap px-4 py-3 text-xs text-muted">{timeAgo(p.posted_at)}</td>
                    <td className="px-4 py-3"><ConfidenceBar value={p.confidence} /></td>
                    <td className="px-4 py-3" onClick={(e) => e.stopPropagation()}>
                      <select aria-label={`Review status for report ${p.id}`} value={p.verification_status} onChange={(e) => change(p, e.target.value as Verification)} className="rounded-lg border border-line bg-white px-2 py-1 text-xs">
                        {Object.entries(VERIFICATION).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pagination total={data.total} limit={data.limit} offset={data.offset} onChange={setOffset} />
        </>
      )}
      <PostDrawer post={open} onClose={() => setOpen(null)} onChanged={() => reload()} />
    </>
  );
}
