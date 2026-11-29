import { useEffect, useMemo, useState } from "react";
import { CircleMarker, MapContainer, Popup, TileLayer, useMap } from "react-leaflet";
import type { LatLngBoundsExpression } from "leaflet";
import { Info } from "lucide-react";
import FilterBar from "../components/FilterBar";
import PostDrawer from "../components/PostDrawer";
import { Badge, Card, ErrorState, Loading, PageHeader, SimBadge, UrgencyBadge, VerificationBadge, useToast } from "../components/ui";
import { api } from "../lib/api";
import { EMPTY, filtersQuery, type Filters } from "../lib/filters";
import { CATEGORY, DISASTER, NEED, markerColor, timeAgo } from "../lib/format";
import { useApi, useDebounced } from "../lib/hooks";
import type { MapMarker, Post } from "../lib/types";

interface MapData { markers: MapMarker[]; unmapped: number; approximate: number; total: number }
const LEGEND = [["#dc2626", "Critical"], ["#ea580c", "High priority"], ["#eab308", "Medium / lower"], ["#2563eb", "General update"], ["#16a34a", "Resource offer"]];

function Fit({ bounds, trigger }: { bounds: LatLngBoundsExpression | null; trigger: string }) {
  const map = useMap();
  useEffect(() => { if (bounds) map.fitBounds(bounds, { padding: [50, 50], maxZoom: 9 }); }, [trigger]); // eslint-disable-line react-hooks/exhaustive-deps
  return null;
}
const rank = (c: string, u: string) => (markerColor(c as never, u as never) === "#dc2626" ? 5 : markerColor(c as never, u as never) === "#ea580c" ? 4 : markerColor(c as never, u as never) === "#eab308" ? 3 : markerColor(c as never, u as never) === "#2563eb" ? 2 : 1);

export default function MapPage() {
  const [filters, setFilters] = useState<Filters>({ ...EMPTY });
  const [approx, setApprox] = useState(true);
  const [open, setOpen] = useState<Post | null>(null);
  const search = useDebounced(filters.search);
  const toast = useToast();
  const { data, error, loading, reload } = useApi<MapData>(`/api/map/markers${filtersQuery({ ...filters, search }, { include_state_level: approx })}`);

  // One circle per (place, colour); most severe is drawn largest and first so smaller ones stay visible on top.
  const groups = useMemo(() => {
    const m = new Map<string, { lat: number; lon: number; color: string; items: MapMarker[]; precision: string }>();
    for (const k of data?.markers ?? []) {
      const color = markerColor(k.category, k.urgency);
      const key = `${k.lat},${k.lon},${color}`;
      if (!m.has(key)) m.set(key, { lat: k.lat, lon: k.lon, color, items: [], precision: k.precision });
      m.get(key)!.items.push(k);
    }
    return [...m.values()].sort((a, b) => rank(b.items[0].category, b.items[0].urgency) - rank(a.items[0].category, a.items[0].urgency));
  }, [data]);
  const bounds: LatLngBoundsExpression | null = groups.length ? (groups.map((g) => [g.lat, g.lon]) as [number, number][]) : null;

  const openPost = async (id: number) => { try { setOpen(await api<Post>(`/api/posts/${id}`)); } catch (e) { toast("error", (e as Error).message); } };

  return (
    <>
      <PageHeader title="Emergency Map" description="Markers appear only where the place name matched a known Indian city or state. Unknown places are never given invented coordinates." />
      <FilterBar value={filters} onChange={setFilters} show={["category", "disaster_type", "urgency", "verification", "simulated"]} sorts={false} />
      <div className="mb-3 flex flex-wrap items-center gap-3 text-xs text-muted">
        <label className="inline-flex cursor-pointer items-center gap-2"><input type="checkbox" checked={approx} onChange={(e) => setApprox(e.target.checked)} className="h-3.5 w-3.5 rounded" />Include state-level (approximate) locations</label>
        {data && <span className="inline-flex items-center gap-1"><Info className="h-3.5 w-3.5" />{data.markers.length} reports on map · {data.unmapped} without a map location · {data.approximate} state-level</span>}
      </div>
      {error && !data ? <ErrorState message={error} onRetry={reload} /> : (
        <Card pad={false} className="relative overflow-hidden">
          {loading && !data && <div className="absolute inset-0 z-[600] grid place-items-center bg-white/70"><Loading /></div>}
          <div className="h-[calc(100vh-330px)] min-h-[440px]">
            <MapContainer center={[22.5, 79]} zoom={5} scrollWheelZoom className="h-full w-full" aria-label="Emergency map">
              <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              <Fit bounds={bounds} trigger={`${JSON.stringify(filters)}${approx}${data ? "1" : "0"}`} />
              {groups.map((g) => {
                const top = g.items[0];
                const radius = 7 + Math.min(10, Math.log2(g.items.length + 1) * 3) + (rank(top.category, top.urgency) >= 4 ? 4 : 0);
                return (
                  <CircleMarker key={`${g.lat},${g.lon},${g.color}`} center={[g.lat, g.lon]} radius={radius}
                    pathOptions={{ color: "#fff", weight: 2, fillColor: g.color, fillOpacity: g.precision === "state" ? 0.55 : 0.9, dashArray: g.precision === "state" ? "3 3" : undefined }}>
                    <Popup maxWidth={340} minWidth={280}>
                      <div className="max-h-72 space-y-3 overflow-y-auto">
                        <div className="text-xs font-semibold text-muted">{top.location_name}{g.precision === "state" ? " · state-level (approximate)" : ""} · {g.items.length} report{g.items.length > 1 ? "s" : ""}</div>
                        {g.items.slice(0, 5).map((k) => (
                          <div key={k.id} className="border-t border-line pt-2 first:border-0 first:pt-0">
                            <div className="flex flex-wrap items-center gap-1">
                              <Badge className={CATEGORY[k.category].bg}>{CATEGORY[k.category].short}</Badge>{k.category !== "resource_offer" && <UrgencyBadge u={k.urgency} />}
                              <VerificationBadge v={k.verification_status} />{k.is_simulated && <SimBadge />}
                            </div>
                            <p className="mt-1.5 text-[13px] leading-snug text-ink">{k.text}</p>
                            <div className="mt-1 text-[11px] text-muted">{k.disaster_type ? DISASTER[k.disaster_type] : "—"} · {timeAgo(k.posted_at)} · AI confidence {Math.round(k.confidence * 100)}%
                              {k.needs.length ? ` · ${k.needs.map((n) => NEED[n] ?? n).join(", ")}` : ""}{k.casualty_mentioned ? " · casualty claim unconfirmed" : ""}</div>
                            <button className="mt-1 text-[11px] font-semibold text-blue-600 hover:underline" onClick={() => openPost(k.id)}>Open full analysis →</button>
                          </div>
                        ))}
                        {g.items.length > 5 && <div className="text-[11px] text-muted">+ {g.items.length - 5} more at this location</div>}
                      </div>
                    </Popup>
                  </CircleMarker>
                );
              })}
            </MapContainer>
          </div>
          <div className="absolute bottom-4 left-4 z-[500] rounded-xl border border-line bg-white/95 p-3 text-xs shadow-lg backdrop-blur">
            <div className="mb-1.5 font-semibold">Legend</div>
            {LEGEND.map(([c, l]) => <div key={l} className="flex items-center gap-2 py-0.5"><span className="h-3 w-3 rounded-full border-2 border-white shadow ring-1 ring-slate-200" style={{ background: c }} />{l}</div>)}
            <div className="mt-1.5 max-w-[170px] border-t border-line pt-1.5 text-[10px] leading-snug text-muted">Dashed, faded = state-level. Several reports at one place appear as one circle; rings show different categories.</div>
          </div>
        </Card>
      )}
      {data && !data.markers.length && !loading && <p className="mt-3 text-center text-sm text-muted">No reports with a known location match these filters.</p>}
      <PostDrawer post={open} onClose={() => setOpen(null)} onChanged={reload} />
    </>
  );
}
