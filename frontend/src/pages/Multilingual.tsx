import { useState } from "react";
import { Languages, Wand2 } from "lucide-react";
import { Badge, Button, Card, CardHeader, ConfidenceBar, EmptyState, ErrorState, Loading, PageHeader, Segmented, Textarea, UrgencyBadge, CategoryBadge } from "../components/ui";
import { api } from "../lib/api";
import { DISASTER, LANGUAGE, NEED, pct } from "../lib/format";
import { useApi } from "../lib/hooks";
import type { Analysis, PostList } from "../lib/types";

const SAMPLES: [string, string][] = [
  ["English", "SOS! 12 people trapped on roof in Ludhiana, water rising fast. Need boat urgently"],
  ["हिन्दी", "पटना के राजेंद्र नगर में घरों में पानी घुस गया है, छत पर 10 लोग हैं, नाव भेजिए"],
  ["ਪੰਜਾਬੀ", "ਜਲੰਧਰ ਵਿੱਚ ਹੜ੍ਹ ਕਾਰਨ 30 ਪਰਿਵਾਰ ਫਸੇ ਹਨ, ਖਾਣਾ ਅਤੇ ਪੀਣ ਵਾਲਾ ਪਾਣੀ ਚਾਹੀਦਾ ਹੈ"],
  ["Hinglish", "Bhai Ludhiana mein bahut paani bhar gaya hai, ghar mein fase hue hain, jaldi bachao"],
  ["Not an emergency", "Fire sale! 50% off all shoes this weekend"],
];

function Structured({ a }: { a: Analysis }) {
  const rows: [string, React.ReactNode][] = [
    ["Language", <>{LANGUAGE[a.language] ?? a.language} <span className="text-muted">({pct(a.language_confidence, 0)}){a.romanized ? " · romanised" : ""}</span></>],
    ["Relevant?", a.is_relevant ? <Badge className="bg-green-50 text-green-700">Emergency-related</Badge> : <Badge className="bg-slate-100 text-slate-600">Filtered out</Badge>],
    ["Category", a.is_relevant ? <CategoryBadge c={a.category} /> : "—"],
    ["Disaster type", a.disaster_type ? DISASTER[a.disaster_type] : "—"],
    ["Urgency", a.is_relevant ? <UrgencyBadge u={a.urgency} /> : "—"],
    ["Location", a.locations.length ? a.locations.map((l) => `${l.name}${l.lat == null ? " (no coordinates)" : l.precision === "state" ? " (state-level)" : ""}`).join(", ") : "—"],
    ["Needs / resources", a.needs.length ? <div className="flex flex-wrap gap-1">{a.needs.map((n) => <Badge key={n.type} className="bg-slate-100 text-slate-700">{NEED[n.type] ?? n.type}</Badge>)}</div> : "—"],
    ["People stated", a.affected_count ?? "—"],
    ["Casualty claim", a.casualty_mentioned ? <Badge className="bg-rose-50 text-rose-700">mentioned{a.casualty_count ? ` (${a.casualty_count})` : ""} · unconfirmed</Badge> : "none detected"],
    ["Confidence", <ConfidenceBar value={a.overall_confidence} />],
    ["Latency", `${a.latency_ms} ms`],
  ];
  return <dl className="divide-y divide-line text-sm">{rows.map(([k, v]) => <div key={k} className="flex gap-3 py-2"><dt className="w-32 shrink-0 text-xs font-medium text-muted">{k}</dt><dd className="min-w-0 flex-1">{v}</dd></div>)}</dl>;
}

export default function Multilingual() {
  const [text, setText] = useState(SAMPLES[1][1]);
  const [result, setResult] = useState<Analysis | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [lang, setLang] = useState("all");
  const stats = useApi<{ by_language: Record<string, number>; by_language_all: Record<string, number> }>("/api/stats/analytics");
  const list = useApi<PostList>(`/api/posts?limit=8&sort=newest${lang === "all" ? "" : `&language=${lang}`}`);

  const analyze = async () => {
    setBusy(true); setErr("");
    try { setResult(await api<Analysis>("/api/nlp/analyze", { method: "POST", body: { text } })); } catch (e) { setErr((e as Error).message); } finally { setBusy(false); }
  };

  return (
    <>
      <PageHeader title="Multilingual Monitoring" description="English, Hindi and Punjabi posts are reduced to the same structure: language, hazard, place, needs, urgency. Try any text below — nothing you type here is saved." />
      <div className="mb-5 grid grid-cols-2 gap-3 md:grid-cols-4">
        {["en", "hi", "pa"].map((k) => (
          <Card key={k} className="flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-lg bg-navy-900 text-sm font-semibold text-white">{k.toUpperCase()}</div>
            <div><div className="text-xs text-muted">{LANGUAGE[k]} posts</div><div className="text-xl font-semibold tabular-nums">{stats.data?.by_language_all[k] ?? 0}</div><div className="text-[10px] text-muted">{stats.data?.by_language[k] ?? 0} emergency-relevant</div></div></Card>
        ))}
        <Card className="flex items-center gap-3"><Languages className="h-8 w-8 text-slate-400" /><div className="text-xs text-muted">Detection uses the writing script (Latin / Devanagari / Gurmukhi)</div></Card>
      </div>

      <Card className="mb-5">
        <CardHeader title="Live analyser" subtitle="Runs the real NLP pipeline on the backend and shows exactly what the dashboard would store" />
        <div className="grid gap-5 lg:grid-cols-2">
          <div>
            <div className="mb-2 flex flex-wrap gap-1.5">{SAMPLES.map(([l, t]) => <button key={l} onClick={() => { setText(t); setResult(null); }} className="rounded-md bg-slate-100 px-2.5 py-1 text-xs text-slate-700 hover:bg-slate-200">{l}</button>)}</div>
            <Textarea rows={6} value={text} onChange={(e) => setText(e.target.value)} maxLength={2000} aria-label="Text to analyse" />
            <Button className="mt-3" onClick={analyze} disabled={busy || text.trim().length < 2}><Wand2 className="h-4 w-4" />{busy ? "Analysing…" : "Analyse"}</Button>
            {err && <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">{err}</p>}
          </div>
          <div className="rounded-xl bg-slate-50 p-4">{result ? <Structured a={result} /> : <p className="py-10 text-center text-sm text-muted">Choose a sample or write your own, then press Analyse.</p>}</div>
        </div>
      </Card>

      <div className="mb-3 flex flex-wrap items-center justify-between gap-2"><h2 className="text-base font-semibold">Original post → extracted structure</h2>
        <Segmented value={lang} onChange={setLang} options={[["all", "All"], ["en", "English"], ["hi", "हिन्दी"], ["pa", "ਪੰਜਾਬੀ"]]} /></div>
      {list.loading && !list.data ? <Loading /> : list.error ? <ErrorState message={list.error} onRetry={list.reload} /> : !list.data?.items.length ? <EmptyState title="No posts in this language" /> : (
        <div className="overflow-x-auto rounded-xl border border-line bg-white">
          <table className="w-full min-w-[820px] text-left text-sm">
            <thead className="border-b border-line bg-slate-50 text-[11px] uppercase tracking-wide text-muted"><tr><th className="px-4 py-3">Original ({lang === "all" ? "any language" : LANGUAGE[lang]})</th><th className="px-3 py-3">Lang</th><th className="px-3 py-3">Category</th><th className="px-3 py-3">Hazard</th><th className="px-3 py-3">Place</th><th className="px-3 py-3">Needs</th><th className="px-3 py-3">Urgency</th></tr></thead>
            <tbody className="divide-y divide-line">{list.data.items.map((p) => (
              <tr key={p.id} className="align-top"><td className="max-w-sm px-4 py-3 text-[13.5px]" lang={p.language}>{p.text}</td>
                <td className="px-3 py-3"><Badge className="bg-navy-900 text-white">{p.language.toUpperCase()}</Badge></td>
                <td className="px-3 py-3"><CategoryBadge c={p.category} /></td><td className="px-3 py-3 text-xs">{p.disaster_type ? DISASTER[p.disaster_type] : "—"}</td>
                <td className="px-3 py-3 text-xs">{p.location_name ?? "—"}</td>
                <td className="px-3 py-3"><div className="flex max-w-[180px] flex-wrap gap-1">{p.needs.map((n) => <Badge key={n.need_type} className="bg-slate-100 text-slate-700">{NEED[n.need_type] ?? n.need_type}</Badge>)}</div></td>
                <td className="px-3 py-3">{p.category === "resource_offer" ? "—" : <UrgencyBadge u={p.urgency} />}</td></tr>))}</tbody>
          </table>
        </div>
      )}
    </>
  );
}
