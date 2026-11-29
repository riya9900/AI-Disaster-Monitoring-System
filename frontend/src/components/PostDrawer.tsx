import { useEffect, useState } from "react";
import { AlertOctagon, CheckCircle2, Cpu, UserCheck } from "lucide-react";
import { api } from "../lib/api";
import { useAuth } from "../lib/auth";
import { CATEGORY, DISASTER, LANGUAGE, NEED, URGENCY, fullTime, pct, sourceLabel } from "../lib/format";
import type { Post, Verification } from "../lib/types";
import { useApi } from "../lib/hooks";
import { Badge, Button, CategoryBadge, ConfidenceBar, Drawer, Loading, SimBadge, Textarea, UrgencyBadge, VerificationBadge, useToast } from "./ui";

interface History { processing: { step: string; detail: string; latency_ms: number; at: string }[]; verification: { old_status: string; new_status: string; note: string; user_email: string; created_at: string }[] }

function Row({ k, children }: { k: string; children: React.ReactNode }) {
  return <div className="flex gap-3 border-b border-line/70 py-2 text-sm last:border-0"><div className="w-36 shrink-0 text-xs font-medium text-muted">{k}</div><div className="min-w-0 flex-1">{children}</div></div>;
}

export default function PostDrawer({ post, onClose, onChanged }: { post: Post | null; onClose: () => void; onChanged?: (p: Post) => void }) {
  const [current, setCurrent] = useState<Post | null>(post);
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const { guard } = useAuth();
  const toast = useToast();
  useEffect(() => { setCurrent(post); setNote(""); }, [post]);
  const hist = useApi<History>(current ? `/api/posts/${current.id}/history` : null, { live: false });
  if (!current) return null;
  const p = current;

  const setStatus = (status: Verification) => guard(async () => {
    setBusy(true);
    try {
      const updated = await api<Post>(`/api/posts/${p.id}/verification`, { method: "PATCH", body: { status, note } });
      setCurrent(updated); setNote(""); onChanged?.(updated); hist.reload();
      toast("ok", `Report #${p.id} marked ${status.replace("_", " ")}`);
    } catch (e) { toast("error", (e as Error).message); } finally { setBusy(false); }
  });

  return (
    <Drawer open onClose={onClose} title={`Report #${p.id}`}>
      <div className="flex flex-wrap gap-1.5">
        <CategoryBadge c={p.category} />{p.category !== "resource_offer" && <UrgencyBadge u={p.urgency} />}<VerificationBadge v={p.verification_status} />{p.is_simulated && <SimBadge />}
      </div>
      <blockquote className="mt-3 rounded-lg border-l-4 border-slate-300 bg-slate-50 p-3 text-[15px] leading-relaxed" lang={p.language}>{p.text}</blockquote>
      <p className="mt-1 text-[11px] text-muted">Original message · {sourceLabel(p.source, p.is_simulated)}{p.author_handle ? ` · @${p.author_handle}` : ""} · {fullTime(p.posted_at)}</p>

      {p.casualty_mentioned && (
        <div className="mt-4 flex gap-2 rounded-lg border border-rose-200 bg-rose-50 p-3 text-xs text-rose-800">
          <AlertOctagon className="mt-0.5 h-4 w-4 shrink-0" />
          <span><b>Unconfirmed casualty / missing-person claim.</b> The AI only detected the wording{p.casualty_count ? ` (number mentioned: ${p.casualty_count})` : ""}. It must not be reported as fact until a reviewer verifies it.</span>
        </div>
      )}

      <h3 className="mb-1 mt-6 flex items-center gap-2 text-sm font-semibold"><Cpu className="h-4 w-4 text-blue-600" />AI prediction <Badge className="bg-blue-50 text-blue-700">not confirmed</Badge></h3>
      <div className="rounded-lg border border-line px-3">
        <Row k="Category">{CATEGORY[p.category].label}<span className="ml-2 text-xs text-muted">{Object.entries(p.category_probs).map(([k, v]) => `${CATEGORY[k as keyof typeof CATEGORY]?.short ?? k} ${pct(v, 0)}`).join(" · ")}</span></Row>
        <Row k="Disaster type">{p.disaster_type ? DISASTER[p.disaster_type] : "—"} <span className="text-xs text-muted">({pct(p.disaster_type_confidence, 0)})</span></Row>
        <Row k="Urgency"><span style={{ color: URGENCY[p.urgency].color }} className="font-semibold">{URGENCY[p.urgency].label}</span> <span className="text-xs text-muted">score {p.urgency_score}{p.urgency_signals.length ? ` · signals: ${p.urgency_signals.join(", ")}` : ""}</span></Row>
        <Row k="Language">{LANGUAGE[p.language] ?? p.language} <span className="text-xs text-muted">({pct(p.language_confidence, 0)})</span></Row>
        <Row k="Location">{p.locations.length ? (
          <ul className="space-y-0.5">{p.locations.map((l) => (
            <li key={l.name}>{l.name}{l.state && l.state !== l.name ? `, ${l.state}` : ""}{l.is_primary && <span className="ml-1 text-xs text-muted">(primary)</span>}
              <span className="ml-2 text-xs text-muted">{l.lat != null ? `${l.precision === "state" ? "state centroid" : "city"} · ${l.lat.toFixed(3)}, ${l.lon?.toFixed(3)}` : "no coordinates (not in gazetteer)"}</span></li>))}</ul>
        ) : <span className="text-muted">Not identified</span>}</Row>
        <Row k="Needs / resources">{p.needs.length ? <div className="flex flex-wrap gap-1.5">{p.needs.map((n) => <Badge key={n.need_type} className="bg-slate-100 text-slate-700" title={`matched: ${n.evidence.join(", ")}`}>{n.kind === "offer" ? "offers " : n.kind === "need" ? "needs " : ""}{NEED[n.need_type] ?? n.need_type}</Badge>)}</div> : "—"}</Row>
        <Row k="People stated">{p.affected_count != null ? p.affected_count.toLocaleString("en-IN") : "—"}</Row>
        <Row k="Confidence"><ConfidenceBar value={p.confidence} /></Row>
        {p.is_duplicate && <Row k="Duplicate">Duplicate of report #{p.duplicate_of_id} (similarity {pct(p.duplicate_similarity, 0)})</Row>}
        {p.analysis_notes.length > 0 && <Row k="Notes">{p.analysis_notes.join("; ")}</Row>}
        <Row k="Model"><span className="text-xs text-muted">{p.model_version} · {p.latency_ms.toFixed(1)} ms</span></Row>
      </div>

      <h3 className="mb-1 mt-6 flex items-center gap-2 text-sm font-semibold"><UserCheck className="h-4 w-4 text-emerald-600" />Human review</h3>
      <div className="rounded-lg border border-line p-3">
        <div className="flex items-center gap-2 text-sm"><VerificationBadge v={p.verification_status} />{p.verified_by && <span className="text-xs text-muted">by {p.verified_by}</span>}</div>
        {p.verification_note && <p className="mt-2 text-sm text-slate-700">“{p.verification_note}”</p>}
        <Textarea className="mt-3" rows={2} placeholder="Basis for your decision (required to verify or reject)…" value={note} onChange={(e) => setNote(e.target.value)} />
        <div className="mt-2 flex flex-wrap gap-2">
          <Button size="sm" variant="secondary" disabled={busy} onClick={() => setStatus("under_review")}>Mark under review</Button>
          <Button size="sm" variant="success" disabled={busy} onClick={() => setStatus("verified")}><CheckCircle2 className="h-3.5 w-3.5" />Verify</Button>
          <Button size="sm" variant="danger" disabled={busy} onClick={() => setStatus("rejected")}>Reject</Button>
          <Button size="sm" variant="ghost" disabled={busy} onClick={() => setStatus("unverified")}>Reset</Button>
        </div>
        {p.is_simulated && <p className="mt-2 text-[11px] text-violet-700">This is simulated demonstration data — reviewing it only exercises the workflow.</p>}
      </div>

      <h3 className="mb-1 mt-6 text-sm font-semibold">History</h3>
      {hist.loading ? <Loading /> : (
        <ol className="space-y-2 border-l-2 border-line pl-4 text-xs">
          {hist.data?.processing.map((h, i) => <li key={`p${i}`}><span className="font-semibold capitalize">{h.step}</span> <span className="text-muted">· {h.detail}</span></li>)}
          {hist.data?.verification.map((v, i) => <li key={`v${i}`}><span className="font-semibold">Review:</span> {v.old_status} → {v.new_status} <span className="text-muted">· {v.user_email} · {fullTime(v.created_at)}{v.note ? ` · “${v.note}”` : ""}</span></li>)}
        </ol>
      )}
    </Drawer>
  );
}
