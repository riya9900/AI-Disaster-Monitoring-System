import { useEffect, useState } from "react";
import { Database, KeyRound, Plug, Save, Trash2 } from "lucide-react";
import { Badge, Button, Card, CardHeader, ErrorState, Field, Loading, PageHeader, useToast } from "../components/ui";
import { API_URL, api } from "../lib/api";
import { useAuth } from "../lib/auth";
import { useLiveStatus } from "../lib/live";
import { setRefreshSeconds, useApi } from "../lib/hooks";
import type { Settings } from "../lib/types";

interface Sys { app: string; version: string; environment: string; database: string; public_read: boolean; bluesky_configured: boolean; simulation_running: boolean; simulation_remaining: number; websocket_clients: number }

export default function SettingsPage() {
  const s = useApi<Settings>("/api/settings", { live: false });
  const sys = useApi<Sys>("/api/system", { live: false });
  const { user, isAdmin, guard, openLogin, logout } = useAuth();
  const live = useLiveStatus();
  const toast = useToast();
  const [form, setForm] = useState<Settings | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (s.data) setForm(s.data); }, [s.data]);
  if (s.loading && !form) return <><PageHeader title="Settings" /><Loading /></>;
  if (s.error && !form) return <><PageHeader title="Settings" /><ErrorState message={s.error} onRetry={s.reload} /></>;
  if (!form) return null;
  const set = <K extends keyof Settings>(k: K, v: Settings[K]) => setForm({ ...form, [k]: v });
  const toggleLang = (l: string) => set("enabled_languages", form.enabled_languages.includes(l) ? form.enabled_languages.filter((x) => x !== l) : [...form.enabled_languages, l]);
  const dirty = JSON.stringify(form) !== JSON.stringify(s.data);

  const save = () => guard(async () => {
    setBusy(true);
    try { const r = await api<Settings>("/api/settings", { method: "PUT", body: form }); setForm(r); setRefreshSeconds(r.refresh_seconds); s.reload(); toast("ok", "Settings saved"); }
    catch (e) { toast("error", (e as Error).message); } finally { setBusy(false); }
  }, "admin");
  const admin = (label: string, fn: () => Promise<string>) => guard(async () => { try { toast("ok", await fn()); sys.reload(); } catch (e) { toast("error", (e as Error).message); } }, "admin");
  const lock = !isAdmin;

  return (
    <>
      <PageHeader title="Settings" description="Language preferences, detection thresholds, data management and system information. Changes need an administrator account." />
      <div className="grid gap-5 xl:grid-cols-2">
        <Card>
          <CardHeader title="Language & detection" subtitle="Applied to every newly processed post" action={<Button size="sm" onClick={save} disabled={!dirty || busy}><Save className="h-3.5 w-3.5" />Save</Button>} />
          <div className="space-y-5">
            <Field label="Monitored languages" hint="Posts in a disabled language are filtered out as not monitored.">
              <div className="flex gap-2">{[["en", "English"], ["hi", "Hindi · हिन्दी"], ["pa", "Punjabi · ਪੰਜਾਬੀ"]].map(([k, l]) => (
                <button key={k} onClick={() => toggleLang(k)} aria-pressed={form.enabled_languages.includes(k)} className={`rounded-lg border px-3 py-1.5 text-sm font-medium transition ${form.enabled_languages.includes(k) ? "border-navy-700 bg-navy-900 text-white" : "border-line bg-white text-muted"}`}>{l}</button>))}</div>
            </Field>
            <Field label={`Duplicate similarity threshold: ${form.duplicate_threshold.toFixed(2)}`} hint="Lower = more aggressive de-duplication. Posts naming different places or numbers are never merged.">
              <input type="range" min={0.3} max={1} step={0.05} value={form.duplicate_threshold} onChange={(e) => set("duplicate_threshold", +e.target.value)} className="w-full accent-navy-800" />
            </Field>
            <Field label={`Low-confidence threshold: ${Math.round(form.low_confidence_threshold * 100)}%`} hint="Posts below this AI confidence get a “Low confidence” flag for closer human review.">
              <input type="range" min={0} max={1} step={0.05} value={form.low_confidence_threshold} onChange={(e) => set("low_confidence_threshold", +e.target.value)} className="w-full accent-navy-800" />
            </Field>
            <div className="grid grid-cols-2 gap-4">
              <Field label="Dashboard refresh (seconds)" hint="Fallback polling; live updates arrive instantly over WebSocket.">
                <input type="number" min={5} max={300} value={form.refresh_seconds} onChange={(e) => set("refresh_seconds", Math.max(5, Math.min(300, +e.target.value || 15)))} className="w-full rounded-lg border border-line px-3 py-2 text-sm" />
              </Field>
              <Field label="Live-simulation interval (seconds)">
                <input type="number" min={1} max={60} value={form.simulation_interval_seconds} onChange={(e) => set("simulation_interval_seconds", Math.max(1, Math.min(60, +e.target.value || 4)))} className="w-full rounded-lg border border-line px-3 py-2 text-sm" />
              </Field>
            </div>
            {lock && <p className="rounded-lg bg-slate-100 px-3 py-2 text-xs text-muted">Sign in as an administrator to save changes.</p>}
          </div>
        </Card>

        <div className="space-y-5">
          <Card>
            <CardHeader title="Account" action={<KeyRound className="h-4 w-4 text-muted" />} />
            {user ? (<div className="flex items-center justify-between"><div><div className="text-sm font-medium">{user.name || user.email}</div><div className="text-xs text-muted">{user.email}</div></div><div className="flex items-center gap-2"><Badge className="bg-navy-900 text-white">{user.role}</Badge><Button size="sm" variant="secondary" onClick={logout}>Sign out</Button></div></div>)
              : (<div className="flex items-center justify-between"><p className="text-sm text-muted">Viewing as guest (read-only).</p><Button size="sm" onClick={openLogin}>Sign in</Button></div>)}
            <p className="mt-3 text-[11px] text-muted">Roles: <b>viewer</b> reads dashboards · <b>reviewer</b> submits posts and verifies reports · <b>admin</b> also changes settings and manages data.</p>
          </Card>

          <Card>
            <CardHeader title="Demo data" subtitle="Simulated events are always labelled; manual and imported posts are never touched by these buttons" action={<Database className="h-4 w-4 text-muted" />} />
            <div className="flex flex-wrap gap-2">
              <Button size="sm" variant="secondary" onClick={() => admin("reset", async () => { const r = await api<{ deleted: number; seeded: number }>("/api/simulation/reset", { method: "POST" }); return `Reset: removed ${r.deleted}, loaded ${r.seeded} simulated posts`; })}>Reset simulated data</Button>
              <Button size="sm" variant="danger" onClick={() => { if (window.confirm("Delete all SIMULATED posts? Manual and imported posts are kept.")) admin("clear", async () => { const r = await api<{ deleted: number }>("/api/simulation", { method: "DELETE" }); return `Deleted ${r.deleted} simulated posts`; }); }}><Trash2 className="h-3.5 w-3.5" />Delete simulated data</Button>
            </div>
            <p className="mt-2 text-[11px] text-muted">{sys.data ? `${sys.data.simulation_remaining} held-back simulated posts are ready for the live stream.` : ""}</p>
          </Card>

          <Card>
            <CardHeader title="Integrations" action={<Plug className="h-4 w-4 text-muted" />} />
            <div className="flex items-center justify-between text-sm"><div><div className="font-medium">Bluesky (official public API)</div><div className="text-xs text-muted">Needs BLUESKY_HANDLE and BLUESKY_APP_PASSWORD in backend/.env</div></div>
              <Badge className={sys.data?.bluesky_configured ? "bg-green-50 text-green-700" : "bg-slate-100 text-slate-600"}>{sys.data?.bluesky_configured ? "Configured" : "Not configured"}</Badge></div>
            <Button className="mt-3" size="sm" variant="secondary" disabled={!sys.data?.bluesky_configured} onClick={() => admin("bsky", async () => { const r = await api<{ imported: number }>("/api/integrations/bluesky/pull", { method: "POST" }); return `Imported ${r.imported} posts from Bluesky`; })}>Pull latest posts</Button>
            <p className="mt-2 text-[11px] text-muted">Without credentials the system runs fully on simulated data, manual entry and file import. This connector has not been tested against the live service.</p>
          </Card>
        </div>

        <Card className="xl:col-span-2">
          <CardHeader title="System information" />
          <dl className="grid gap-x-8 gap-y-3 text-sm sm:grid-cols-2 lg:grid-cols-3">
            {([["Application", sys.data ? `${sys.data.app} v${sys.data.version}` : "…"], ["Environment", sys.data?.environment ?? "…"], ["Database", sys.data?.database ?? "…"], ["API address", API_URL], ["Live updates", live ? "WebSocket connected" : "Offline — polling"], ["Public viewing", sys.data ? (sys.data.public_read ? "Enabled" : "Sign-in required") : "…"], ["NLP model", "TF-IDF char n-grams + logistic regression, plus multilingual lexicons"], ["Map data", "OpenStreetMap tiles; built-in gazetteer of Indian cities and states"]] as [string, string][]).map(([k, v]) => <div key={k}><dt className="text-xs text-muted">{k}</dt><dd className="font-medium">{v}</dd></div>)}
          </dl>
        </Card>
      </div>
    </>
  );
}
