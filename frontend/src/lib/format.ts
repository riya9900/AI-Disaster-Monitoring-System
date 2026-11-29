import type { Category, Urgency, Verification } from "./types";

export const URGENCY: Record<Urgency, { label: string; color: string; bg: string; ring: string; rank: number }> = {
  critical: { label: "Critical", color: "#dc2626", bg: "bg-red-50 text-red-700", ring: "ring-red-200", rank: 4 },
  high: { label: "High", color: "#ea580c", bg: "bg-orange-50 text-orange-700", ring: "ring-orange-200", rank: 3 },
  medium: { label: "Medium", color: "#ca8a04", bg: "bg-yellow-50 text-yellow-800", ring: "ring-yellow-200", rank: 2 },
  low: { label: "Low", color: "#64748b", bg: "bg-slate-100 text-slate-600", ring: "ring-slate-200", rank: 1 },
};
export const CATEGORY: Record<Category, { label: string; short: string; color: string; bg: string }> = {
  rescue_request: { label: "Rescue request", short: "Rescue", color: "#dc2626", bg: "bg-red-50 text-red-700" },
  resource_offer: { label: "Resource offer", short: "Offer", color: "#16a34a", bg: "bg-green-50 text-green-700" },
  general_update: { label: "General update", short: "Update", color: "#2563eb", bg: "bg-blue-50 text-blue-700" },
  irrelevant: { label: "Filtered (not emergency)", short: "Filtered", color: "#94a3b8", bg: "bg-slate-100 text-slate-500" },
};
export const VERIFICATION: Record<Verification, { label: string; bg: string }> = {
  unverified: { label: "Unverified", bg: "bg-amber-50 text-amber-800" },
  under_review: { label: "Under review", bg: "bg-sky-50 text-sky-700" },
  verified: { label: "Verified", bg: "bg-emerald-50 text-emerald-700" },
  rejected: { label: "Rejected", bg: "bg-slate-200 text-slate-600" },
};
export const DISASTER: Record<string, string> = {
  flood: "Flood", earthquake: "Earthquake", fire: "Fire", landslide: "Landslide", storm: "Storm / cyclone", other: "Other emergency",
};
export const DISASTER_COLORS: Record<string, string> = {
  flood: "#2563eb", earthquake: "#92400e", fire: "#ea580c", landslide: "#a16207", storm: "#7c3aed", other: "#64748b",
};
export const LANGUAGE: Record<string, string> = { en: "English", hi: "Hindi", pa: "Punjabi", unknown: "Unknown" };
export const NEED: Record<string, string> = {
  food: "Food", water: "Drinking water", medicine: "Medicines", medical_team: "Medical team / ambulance", shelter: "Shelter",
  rescue: "Rescue team", boat: "Boats", clothing: "Blankets & clothing", transport: "Transport / fuel", power: "Power / generator",
};

/** Marker colour: red/orange/yellow = rescue by urgency, blue = update, green = offer. */
export function markerColor(category: Category, urgency: Urgency): string {
  if (category === "resource_offer") return "#16a34a";
  if (category === "general_update") return "#2563eb";
  return urgency === "critical" ? "#dc2626" : urgency === "high" ? "#ea580c" : "#eab308";
}

export const pct = (v: number | undefined | null, d = 1) => (v === undefined || v === null ? "—" : `${(v * 100).toFixed(d)}%`);
export const num = (v: number | undefined | null) => (v === undefined || v === null ? "—" : v.toLocaleString("en-IN"));

export function timeAgo(iso: string): string {
  const d = new Date(iso.endsWith("Z") || iso.includes("+") ? iso : iso + "Z");
  const s = Math.max(0, (Date.now() - d.getTime()) / 1000);
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.floor(s / 60)} min ago`;
  if (s < 86400) return `${Math.floor(s / 3600)} h ago`;
  return `${Math.floor(s / 86400)} d ago`;
}
export function fullTime(iso: string): string {
  const d = new Date(iso.endsWith("Z") || iso.includes("+") ? iso : iso + "Z");
  return d.toLocaleString("en-IN", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
}
export function sourceLabel(s: string, simulated: boolean) {
  if (simulated) return "Simulated";
  return ({ manual: "Manual entry", import: "File import", bluesky: "Bluesky" } as Record<string, string>)[s] ?? s;
}
