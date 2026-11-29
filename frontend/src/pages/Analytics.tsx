import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis, Legend } from "recharts";
import { FlaskConical, Play, Printer } from "lucide-react";
import { Badge, Button, Card, CardHeader, EmptyState, ErrorState, Loading, PageHeader, useToast } from "../components/ui";
import { api } from "../lib/api";
import { useAuth } from "../lib/auth";
import { CATEGORY, DISASTER, DISASTER_COLORS, LANGUAGE, URGENCY, num, pct } from "../lib/format";
import { useApi } from "../lib/hooks";

/* eslint-disable @typescript-eslint/no-explicit-any */
const tip = { contentStyle: { borderRadius: 10, border: "1px solid #e3e8f0", fontSize: 12 } };

function Metric({ label, value, sub, detail }: { label: string; value: string; sub?: string; detail?: string }) {
  return (
    <div className="rounded-xl border border-line bg-white p-4">
      <div className="text-xs font-medium text-muted">{label}</div>
      <div className="mt-1.5 text-2xl font-semibold tabular-nums tracking-tight">{value}</div>
      {sub && <div className="mt-0.5 text-[11px] text-muted">{sub}</div>}
      {detail && <div className="mt-1 text-[10px] text-slate-400">{detail}</div>}
    </div>
  );
}

export default function Analytics() {
  const { data, error, loading, reload } = useApi<any>("/api/stats/analytics");
  const [busy, setBusy] = useState(false);
  const { guard } = useAuth();
  const toast = useToast();
  const runEval = () => guard(async () => {
    setBusy(true);
    try { await api("/api/evaluation/run", { method: "POST" }); toast("ok", "Evaluation re-run on the labelled test set"); reload(); }
    catch (e) { toast("error", (e as Error).message); } finally { setBusy(false); }
  });
  if (loading && !data) return <><PageHeader title="Analytics & Reports" /><Loading /></>;
  if (error && !data) return <><PageHeader title="Analytics & Reports" /><ErrorState message={error} onRetry={reload} /></>;
  const d = data;
  const ev = d.evaluation?.metrics;
  const cat = Object.entries(d.category_distribution).filter(([k]) => k !== "irrelevant").map(([k, v]) => ({ name: (CATEGORY as any)[k]?.label ?? k, value: v as number, color: (CATEGORY as any)[k]?.color }));
  const urg = (["critical", "high", "medium", "low"] as const).map((u) => ({ name: URGENCY[u].label, value: d.urgency_distribution[u] ?? 0, color: URGENCY[u].color }));
  const lang = Object.entries(d.by_language).map(([k, v]) => ({ name: LANGUAGE[k] ?? k, value: v as number }));
  const types = Object.entries(d.disaster_types).map(([k, v]) => ({ key: k, name: DISASTER[k] ?? k, value: v as number }));

  return (
    <>
      <PageHeader title="Analytics & Reports" description="Pipeline throughput from live data, and model quality measured on a hand-labelled test set. Every number is calculated — none are typed in."
        actions={<><Button variant="secondary" size="sm" onClick={() => window.print()}><Printer className="h-3.5 w-3.5" />Print / save PDF</Button></>} />

      <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
        <Metric label="Posts processed" value={num(d.processed_total)} />
        <Metric label="Emergency-relevant" value={num(d.relevant)} sub={`${pct(d.processed_total ? d.relevant / d.processed_total : 0, 0)} of processed`} />
        <Metric label="Filtered as irrelevant" value={num(d.irrelevant)} />
        <Metric label="Duplicates filtered" value={num(d.duplicates.total)} sub={`${d.duplicates.exact} exact · ${d.duplicates.near} near-duplicate`} detail={`${pct(d.duplicates.share_of_relevant)} of relevant posts`} />
        <Metric label="Processing latency (mean)" value={`${d.live_latency_ms.mean} ms`} sub={`p95 ${d.live_latency_ms.p95} ms`} detail={`measured over ${d.live_latency_ms.samples} stored posts`} />
        <Metric label="Low-confidence posts" value={num(d.needs_review)} sub="flagged for human review" />
      </div>

      <Card className="mt-5">
        <CardHeader title="Model evaluation" subtitle={d.evaluation ? `Run ${new Date(d.evaluation.created_at + "Z").toLocaleString("en-IN")} · ${d.evaluation.model_version}` : "No evaluation yet"}
          action={<Button size="sm" onClick={runEval} disabled={busy}><Play className="h-3.5 w-3.5" />{busy ? "Running…" : "Re-run evaluation"}</Button>} />
        {!ev ? <EmptyState title="No evaluation yet" text="Sign in and press Re-run evaluation." /> : (
          <>
            <div className="mb-4 flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900">
              <FlaskConical className="mt-0.5 h-4 w-4 shrink-0" />
              <span>Measured on <b>{ev.dataset.posts} hand-labelled posts</b> ({Object.entries(ev.dataset.languages).map(([k, v]) => `${LANGUAGE[k]} ${v}`).join(", ")}) and {ev.dataset.duplicate_pairs} duplicate pairs. This is a small <b>development set</b> that was also used while tuning the word lists, so scores are optimistic and will be lower on real, messy social-media text.</span>
            </div>
            <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
              <Metric label="Classification accuracy" value={pct(ev.category.accuracy)} sub={`macro-F1 ${pct(ev.category.macro_f1)}`} detail="rescue / offer / update" />
              <Metric label="Relevance filtering F1" value={pct(ev.relevance.f1)} sub={`precision ${pct(ev.relevance.precision)} · recall ${pct(ev.relevance.recall)}`} />
              <Metric label="Location extraction F1" value={pct(ev.location.f1)} sub={`precision ${pct(ev.location.precision)} · recall ${pct(ev.location.recall)}`} detail={`primary place correct: ${pct(ev.location.primary_accuracy)}`} />
              <Metric label="Need extraction F1" value={pct(ev.needs.f1)} sub={`precision ${pct(ev.needs.precision)} · recall ${pct(ev.needs.recall)}`} />
              <Metric label="Disaster type accuracy" value={pct(ev.disaster_type.accuracy)} />
              <Metric label="Urgency accuracy" value={pct(ev.urgency.accuracy)} sub={`within one level ${pct(ev.urgency.within_one_level)}`} detail="subjective label — hardest task" />
              <Metric label="Language detection" value={pct(ev.language_detection.accuracy)} />
              <Metric label="Duplicate detection F1" value={pct(ev.duplicates.f1)} sub={`precision ${pct(ev.duplicates.precision)} · recall ${pct(ev.duplicates.recall)}`} detail={`similarity threshold ${ev.duplicates.threshold}`} />
              <Metric label="People-count extraction" value={pct(ev.affected_count.accuracy)} detail={`${ev.affected_count.evaluated} posts with a stated number`} />
              <Metric label="Casualty-mention detection" value={pct(ev.casualty_mention.accuracy)} />
              <Metric label="Evaluation latency (mean)" value={`${ev.latency_ms.mean} ms`} sub={`median ${ev.latency_ms.median} · p95 ${ev.latency_ms.p95}`} />
            </div>

            <div className="mt-5 grid gap-5 lg:grid-cols-2">
              <div>
                <h4 className="mb-2 text-sm font-semibold">Confusion matrix (rows = true, columns = predicted)</h4>
                <table className="w-full text-center text-xs"><thead><tr><th /><>{ev.category.labels.map((l: string) => <th key={l} className="px-2 pb-1 font-medium text-muted">{(CATEGORY as any)[l].short}</th>)}</></tr></thead>
                  <tbody>{ev.category.labels.map((g: string) => <tr key={g}><td className="pr-2 text-right font-medium">{(CATEGORY as any)[g].short}</td>{ev.category.labels.map((p: string) => {
                    const v = ev.category.confusion[g][p]; return <td key={p} className="h-10 rounded-md font-semibold tabular-nums" style={{ background: g === p ? `rgba(22,163,74,${0.15 + Math.min(0.7, v / 20)})` : v ? "rgba(220,38,38,.18)" : "#f4f6fa" }}>{v}</td>; })}</tr>)}</tbody></table>
              </div>
              <div>
                <h4 className="mb-2 text-sm font-semibold">Per language</h4>
                <table className="w-full text-left text-xs"><thead className="text-muted"><tr><th className="py-1">Language</th><th>Posts</th><th>Relevance acc.</th><th>Category acc.</th></tr></thead>
                  <tbody className="divide-y divide-line">{Object.entries(ev.per_language).map(([k, v]: any) => <tr key={k}><td className="py-2 font-medium">{LANGUAGE[k] ?? k}</td><td>{v.n}</td><td>{pct(v.relevance_accuracy)}</td><td>{pct(v.category_accuracy)}</td></tr>)}</tbody></table>
                <p className="mt-2 text-[11px] text-muted">Romanised Hindi ("Hinglish", Latin script) is only partly supported — see Limitations in the README.</p>
              </div>
            </div>
            {ev.errors?.length > 0 && (
              <details className="mt-5 rounded-lg border border-line p-3 text-xs">
                <summary className="cursor-pointer font-semibold">Show disagreements with the labels ({ev.errors.length})</summary>
                <ul className="mt-2 space-y-1.5">{ev.errors.slice(0, 40).map((e: any, i: number) => <li key={i} className="flex gap-2"><Badge className="bg-slate-100 text-slate-700">{e.id} · {e.kind}</Badge><span><b>{String(e.gold)}</b> → {String(e.pred)} <span className="text-muted">— {e.text.slice(0, 90)}</span></span></li>)}</ul>
              </details>
            )}
          </>
        )}
      </Card>

      <div className="mt-5 grid gap-5 lg:grid-cols-2 xl:grid-cols-4">
        <Card><CardHeader title="Category distribution" /><div className="h-52"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={cat} dataKey="value" nameKey="name" innerRadius={40} outerRadius={70} stroke="none">{cat.map((c) => <Cell key={c.name} fill={c.color} />)}</Pie><Tooltip {...tip} /><Legend iconType="circle" wrapperStyle={{ fontSize: 11 }} /></PieChart></ResponsiveContainer></div></Card>
        <Card><CardHeader title="Urgency distribution" /><div className="h-52"><ResponsiveContainer width="100%" height="100%"><BarChart data={urg}><CartesianGrid vertical={false} stroke="#e8edf4" /><XAxis dataKey="name" tick={{ fontSize: 11 }} tickLine={false} axisLine={false} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} tickLine={false} axisLine={false} width={28} /><Tooltip {...tip} /><Bar dataKey="value" name="Posts" radius={[6, 6, 0, 0]}>{urg.map((u) => <Cell key={u.name} fill={u.color} />)}</Bar></BarChart></ResponsiveContainer></div></Card>
        <Card><CardHeader title="Disaster types" /><div className="h-52"><ResponsiveContainer width="100%" height="100%"><BarChart data={types}><CartesianGrid vertical={false} stroke="#e8edf4" /><XAxis dataKey="name" tick={{ fontSize: 10 }} tickLine={false} axisLine={false} interval={0} /><YAxis allowDecimals={false} tick={{ fontSize: 11 }} tickLine={false} axisLine={false} width={28} /><Tooltip {...tip} /><Bar dataKey="value" name="Posts" radius={[6, 6, 0, 0]}>{types.map((t) => <Cell key={t.key} fill={DISASTER_COLORS[t.key] ?? "#64748b"} />)}</Bar></BarChart></ResponsiveContainer></div></Card>
        <Card><CardHeader title="Languages (relevant posts)" /><div className="h-52"><ResponsiveContainer width="100%" height="100%"><BarChart data={lang} layout="vertical"><XAxis type="number" hide /><YAxis type="category" dataKey="name" width={64} tick={{ fontSize: 12 }} tickLine={false} axisLine={false} /><Tooltip {...tip} /><Bar dataKey="value" name="Posts" fill="#1b3160" radius={[0, 6, 6, 0]} barSize={18} /></BarChart></ResponsiveContainer></div></Card>
      </div>
    </>
  );
}
