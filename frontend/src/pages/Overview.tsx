import { Link, useNavigate } from "react-router-dom";
import { Activity, AlertTriangle, CheckCircle2, Droplets, FlaskConical, HeartPulse, Home, LifeBuoy, PackageOpen, Radio } from "lucide-react";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import PostCard from "../components/PostCard";
import PostDrawer from "../components/PostDrawer";
import { Badge, Card, CardHeader, EmptyState, ErrorState, PageHeader, Skeleton, StatCard } from "../components/ui";
import { DISASTER, DISASTER_COLORS, URGENCY, num, timeAgo } from "../lib/format";
import { useApi } from "../lib/hooks";
import type { Overview as OverviewData, Post } from "../lib/types";
import { useState } from "react";

const tip = { contentStyle: { borderRadius: 10, border: "1px solid #e3e8f0", fontSize: 12, boxShadow: "0 8px 24px rgba(15,27,51,.12)" } };
const ACT: Record<string, { label: string; cls: string }> = {
  classified: { label: "Classified", cls: "bg-blue-50 text-blue-700" }, filtered: { label: "Filtered", cls: "bg-slate-100 text-slate-600" },
  duplicate: { label: "Duplicate", cls: "bg-amber-50 text-amber-800" }, verification: { label: "Review", cls: "bg-emerald-50 text-emerald-700" },
};

export default function Overview() {
  const { data, error, loading, reload } = useApi<OverviewData>("/api/stats/overview");
  const nav = useNavigate();
  const [open, setOpen] = useState<Post | null>(null);
  if (error && !data) return <><PageHeader title="Overview" /><ErrorState message={error} onRetry={reload} /></>;
  const c = data?.cards;
  const hours = data?.timeline.map((t) => ({ ...t, label: new Date(t.hour + "Z").toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit", hour12: false }) })) ?? [];
  const priority = (["critical", "high", "medium", "low"] as const).map((u) => ({ name: URGENCY[u].label, value: data?.priority_distribution[u] ?? 0, color: URGENCY[u].color }));
  const types = Object.entries(data?.disaster_types ?? {}).map(([k, v]) => ({ key: k, name: DISASTER[k] ?? k, value: v })).sort((a, b) => b.value - a.value);

  return (
    <>
      <PageHeader title="Situation overview" description="Real-time picture of disaster-related public posts after AI filtering, de-duplication and classification."
        actions={<Link to="/monitoring" className="inline-flex items-center gap-1.5 rounded-lg bg-navy-800 px-3.5 py-2 text-sm font-medium text-white hover:bg-navy-700"><Radio className="h-4 w-4" />Open live feed</Link>} />
      {data?.has_simulated && (
        <div className="mb-5 flex items-center gap-2 rounded-xl border border-violet-200 bg-violet-50 px-4 py-2.5 text-xs text-violet-900">
          <FlaskConical className="h-4 w-4 shrink-0" /><span><b>Demonstration mode:</b> this dashboard includes <b>simulated</b> disaster events (clearly marked). They are not real posts or real emergencies.</span>
        </div>
      )}
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {loading && !c ? Array.from({ length: 8 }).map((_, i) => <Skeleton key={i} className="h-[104px]" />) : <>
          <StatCard label="Monitored posts" value={num(c?.monitored_posts)} icon={<Activity className="h-4 w-4" />} tone="blue" hint={`${num(c?.processed_total)} processed · ${num(c?.filtered_irrelevant)} filtered · ${num(c?.duplicates_filtered)} duplicates`} onClick={() => nav("/monitoring")} />
          <StatCard label="Rescue requests" value={num(c?.rescue_requests)} icon={<LifeBuoy className="h-4 w-4" />} tone="red" onClick={() => nav("/rescue")} hint="asking for help" />
          <StatCard label="Critical emergencies" value={num(c?.critical_emergencies)} icon={<AlertTriangle className="h-4 w-4" />} tone="red" hint="immediate danger signals" onClick={() => nav("/rescue")} />
          <StatCard label="Medical assistance" value={num(c?.medical_requests)} icon={<HeartPulse className="h-4 w-4" />} tone="orange" hint="medicine / doctor / ambulance" onClick={() => nav("/needs")} />
          <StatCard label="Food & water requests" value={num(c?.food_water_requests)} icon={<Droplets className="h-4 w-4" />} tone="yellow" onClick={() => nav("/needs")} />
          <StatCard label="Shelter requests" value={num(c?.shelter_requests)} icon={<Home className="h-4 w-4" />} tone="yellow" hint="incl. blankets & clothing" onClick={() => nav("/needs")} />
          <StatCard label="Available resources" value={num(c?.resource_offers)} icon={<PackageOpen className="h-4 w-4" />} tone="green" hint="posts offering help" onClick={() => nav("/resources")} />
          <StatCard label="Verified / unverified" value={<span>{num(c?.verified)}<span className="text-slate-400"> / </span>{num(c?.unverified)}</span>} icon={<CheckCircle2 className="h-4 w-4" />} tone="slate" hint={`${num(c?.unverified_casualty_reports)} casualty claims unconfirmed`} onClick={() => nav("/verification")} />
        </>}
      </div>

      <div className="mt-5 grid grid-cols-1 gap-5 xl:grid-cols-3">
        <Card className="xl:col-span-2">
          <CardHeader title="Posts per hour" subtitle="Last 24 hours, by category (by post time)" />
          <div className="h-64"><ResponsiveContainer width="100%" height="100%">
            <AreaChart data={hours} margin={{ left: -18, right: 8, top: 5 }}>
              <defs>{[["r", "#dc2626"], ["o", "#16a34a"], ["u", "#2563eb"]].map(([id, col]) => <linearGradient key={id} id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor={col} stopOpacity={0.35} /><stop offset="95%" stopColor={col} stopOpacity={0.02} /></linearGradient>)}</defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#e8edf4" vertical={false} />
              <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#64748b" }} interval={3} tickLine={false} axisLine={false} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#64748b" }} tickLine={false} axisLine={false} />
              <Tooltip {...tip} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
              <Area type="monotone" stackId="1" dataKey="rescue_request" name="Rescue requests" stroke="#dc2626" fill="url(#r)" strokeWidth={2} />
              <Area type="monotone" stackId="1" dataKey="general_update" name="Updates" stroke="#2563eb" fill="url(#u)" strokeWidth={2} />
              <Area type="monotone" stackId="1" dataKey="resource_offer" name="Offers" stroke="#16a34a" fill="url(#o)" strokeWidth={2} />
            </AreaChart></ResponsiveContainer></div>
        </Card>
        <Card>
          <CardHeader title="Priority distribution" subtitle="AI-assessed urgency of monitored posts" />
          <div className="h-64"><ResponsiveContainer width="100%" height="100%">
            <PieChart><Pie data={priority} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={2} stroke="none">{priority.map((p) => <Cell key={p.name} fill={p.color} />)}</Pie>
              <Tooltip {...tip} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} /></PieChart></ResponsiveContainer></div>
        </Card>
        <Card>
          <CardHeader title="Disaster categories" subtitle="Detected hazard type" />
          {types.length ? <div className="h-56"><ResponsiveContainer width="100%" height="100%">
            <BarChart data={types} layout="vertical" margin={{ left: 10, right: 12 }}>
              <XAxis type="number" allowDecimals={false} hide /><YAxis type="category" dataKey="name" width={110} tick={{ fontSize: 12, fill: "#334155" }} tickLine={false} axisLine={false} />
              <Tooltip {...tip} cursor={{ fill: "#f1f5f9" }} /><Bar dataKey="value" name="Posts" radius={[0, 6, 6, 0]} barSize={16}>{types.map((t) => <Cell key={t.key} fill={DISASTER_COLORS[t.key] ?? "#64748b"} />)}</Bar>
            </BarChart></ResponsiveContainer></div> : <EmptyState title="No data yet" />}
        </Card>
        <Card>
          <CardHeader title="Most affected locations" subtitle="Posts per place (critical in red)" />
          {data?.top_locations.length ? <div className="h-56"><ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.top_locations.map((l) => ({ ...l, other: l.count - l.critical }))} layout="vertical" margin={{ left: 10, right: 12 }}>
              <XAxis type="number" allowDecimals={false} hide /><YAxis type="category" dataKey="name" width={90} tick={{ fontSize: 12, fill: "#334155" }} tickLine={false} axisLine={false} />
              <Tooltip {...tip} cursor={{ fill: "#f1f5f9" }} /><Bar stackId="a" dataKey="critical" name="Critical" fill="#dc2626" barSize={16} /><Bar stackId="a" dataKey="other" name="Other" fill="#94a3b8" radius={[0, 6, 6, 0]} barSize={16} />
            </BarChart></ResponsiveContainer></div> : <EmptyState title="No located posts yet" />}
        </Card>
        <Card>
          <CardHeader title="Latest activity" subtitle="Processing and review events" />
          <ul className="max-h-56 space-y-2.5 overflow-y-auto pr-1">
            {data?.activity.length ? data.activity.map((a, i) => (
              <li key={i} className="flex gap-2 text-xs"><Badge className={ACT[a.type]?.cls ?? "bg-slate-100"}>{ACT[a.type]?.label ?? a.type}</Badge>
                <div className="min-w-0"><div className="truncate text-slate-700" title={a.text}>{a.text}</div><div className="text-[10px] text-muted">#{a.post_id} · {timeAgo(a.at)}{a.type === "verification" ? ` · ${a.detail}` : ""}</div></div></li>
            )) : <li className="text-xs text-muted">Nothing yet.</li>}
          </ul>
        </Card>
      </div>

      <Card className="mt-5" pad={false}>
        <div className="p-5 pb-3"><CardHeader title="Recent emergency reports" subtitle="Most urgent recent rescue requests — all unverified until reviewed" action={<Link to="/rescue" className="text-xs font-medium text-blue-600 hover:underline">View all →</Link>} /></div>
        <div className="grid gap-3 px-5 pb-5 lg:grid-cols-2">
          {loading && !data ? <Skeleton className="h-28" /> : data?.recent_reports.length ? data.recent_reports.map((p) => <PostCard key={p.id} post={p} onOpen={setOpen} compact />) : <div className="lg:col-span-2"><EmptyState title="No rescue requests yet" text="Load simulated events or submit a post from Live Monitoring." action={<Link to="/monitoring" className="text-sm font-medium text-blue-600">Go to Live Monitoring</Link>} /></div>}
        </div>
      </Card>
      <PostDrawer post={open} onClose={() => setOpen(null)} onChanged={reload} />
    </>
  );
}
