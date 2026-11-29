import { useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { FileUp, FlaskConical, Pause, Play, PlusCircle } from "lucide-react";
import FilterBar from "../components/FilterBar";
import PostFeed from "../components/PostFeed";
import SubmitModal from "../components/SubmitModal";
import { Button, PageHeader, Segmented, Select, useToast } from "../components/ui";
import { api } from "../lib/api";
import { useAuth } from "../lib/auth";
import { useApi } from "../lib/hooks";

type View = "active" | "irrelevant" | "duplicate";
interface Sys { simulation_running: boolean; simulation_remaining: number }

export default function Monitoring() {
  const [params] = useSearchParams();
  const [view, setView] = useState<View>("active");
  const [open, setOpen] = useState(false);
  const [scenario, setScenario] = useState("all");
  const file = useRef<HTMLInputElement>(null);
  const { guard } = useAuth();
  const toast = useToast();
  const sys = useApi<Sys>("/api/system", { pollSeconds: 5 });

  const run = (fn: () => Promise<string>) => guard(async () => { try { toast("ok", await fn()); sys.reload(); } catch (e) { toast("error", (e as Error).message); } });
  const importFile = (f: File | undefined, reload: () => void) => guard(async () => {
    if (!f) return;
    const form = new FormData(); form.append("file", f);
    try {
      const r = await api<{ imported: number; relevant: number; duplicates: number; filtered: number; skipped: number }>("/api/posts/import", { method: "POST", form });
      toast("ok", `Imported ${r.imported}: ${r.relevant} relevant, ${r.filtered} filtered, ${r.duplicates} duplicates, ${r.skipped} skipped`); reload();
    } catch (e) { toast("error", (e as Error).message); }
  });

  return (
    <>
      <PageHeader title="Live Disaster Monitoring" description="Every incoming post is analysed on arrival: language, disaster type, location, needs, urgency and confidence. Irrelevant posts and duplicates are filtered out of the emergency views but kept for audit."
        actions={<Segmented<View> value={view} onChange={setView} options={[["active", "Emergency posts"], ["irrelevant", "Filtered out"], ["duplicate", "Duplicates"]]} />} />
      <PostFeed key={view + (params.get("search") ?? "")} fixed={view === "active" ? {} : { only_hidden: view }}
        initial={{ search: params.get("search") ?? "" }}
        show={view === "active" ? ["category", "disaster_type", "urgency", "verification", "language", "need", "simulated", "casualty"] : ["language", "simulated"]}
        empty={view === "active" ? undefined : undefined}
        topSlot={(reload) => (
          <div className="mb-4 flex flex-wrap items-center gap-2 rounded-xl border border-dashed border-violet-300 bg-violet-50/50 p-3">
            <FlaskConical className="h-4 w-4 text-violet-600" />
            <span className="text-xs text-violet-900"><b>Data sources:</b> simulated events, manual entry, CSV/JSON import. No real social-media feed is connected unless an official API is configured.</span>
            <div className="ml-auto flex flex-wrap items-center gap-2">
              <Select label="Scenario" value={scenario} onChange={setScenario} options={[["all", "All scenarios"], ["flood", "Floods"], ["earthquake", "Earthquake"], ["fire", "Fires"]]} />
              <Button size="sm" variant="secondary" disabled={sys.data?.simulation_remaining === 0 && false} onClick={() => run(async () => { const r = await api<{ released: number }>("/api/simulation/seed", { method: "POST", body: { scenario, count: 5 } }); reload(); return `Added ${r.released} simulated posts`; })}>Add 5 simulated</Button>
              {sys.data?.simulation_running ? (
                <Button size="sm" variant="danger" onClick={() => run(async () => { await api("/api/simulation/stop", { method: "POST" }); return "Live simulation stopped"; })}><Pause className="h-3.5 w-3.5" />Stop live stream</Button>
              ) : (
                <Button size="sm" onClick={() => run(async () => { await api("/api/simulation/start", { method: "POST", body: { scenario, count: 1 } }); return "Live simulation started — new posts will appear automatically"; })}><Play className="h-3.5 w-3.5" />Start live stream</Button>
              )}
              <Button size="sm" variant="secondary" onClick={() => guard(() => file.current?.click())}><FileUp className="h-3.5 w-3.5" />Import CSV/JSON</Button>
              <Button size="sm" onClick={() => guard(() => setOpen(true))}><PlusCircle className="h-3.5 w-3.5" />Submit post</Button>
              <input ref={file} type="file" accept=".csv,.json" hidden onChange={(e) => { importFile(e.target.files?.[0], reload); e.target.value = ""; }} />
              <SubmitModal open={open} onClose={() => setOpen(false)} onDone={reload} />
            </div>
          </div>
        )} />
    </>
  );
}
export { FilterBar };
