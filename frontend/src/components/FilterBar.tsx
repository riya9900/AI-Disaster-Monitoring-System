import { Search, X } from "lucide-react";
import { DISASTER, LANGUAGE, NEED } from "../lib/format";
import { EMPTY, type Filters } from "../lib/filters";
import { Button, Input, Select } from "./ui";

const opt = (all: string, rec: Record<string, string>): [string, string][] => [["all", all], ...Object.entries(rec)];
const OPTIONS: Record<string, { label: string; options: [string, string][] }> = {
  category: { label: "Category", options: [["all", "All categories"], ["rescue_request", "Rescue requests"], ["resource_offer", "Resource offers"], ["general_update", "General updates"]] },
  disaster_type: { label: "Disaster", options: opt("All disasters", DISASTER) },
  urgency: { label: "Urgency", options: [["all", "All urgency"], ["critical", "Critical"], ["high", "High"], ["medium", "Medium"], ["low", "Low"]] },
  verification: { label: "Verification", options: [["all", "Any verification"], ["unverified", "Unverified"], ["under_review", "Under review"], ["verified", "Verified"], ["rejected", "Rejected"]] },
  language: { label: "Language", options: opt("All languages", { en: "English", hi: "Hindi", pa: "Punjabi" }) },
  need: { label: "Need", options: opt("Any resource", NEED) },
  simulated: { label: "Data", options: [["all", "Real + simulated"], ["real", "Real only"], ["sim", "Simulated only"]] },
  casualty: { label: "Casualty", options: [["all", "Any"], ["yes", "Casualty mentioned"]] },
  needs_review: { label: "Review", options: [["all", "Any confidence"], ["yes", "Low confidence only"]] },
};

export default function FilterBar({ value, onChange, show, sorts = true }: {
  value: Filters; onChange: (f: Filters) => void; show: (keyof typeof OPTIONS)[]; sorts?: boolean;
}) {
  const set = (k: keyof Filters, v: string) => onChange({ ...value, [k]: v });
  const dirty = JSON.stringify({ ...value, sort: "" }) !== JSON.stringify({ ...EMPTY, sort: "" });
  return (
    <div className="mb-4 flex flex-wrap items-center gap-2 rounded-xl border border-line bg-white p-3">
      <div className="relative min-w-[200px] flex-1">
        <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <Input className="pl-9" placeholder="Search message, place or author…" aria-label="Search" value={value.search} onChange={(e) => set("search", e.target.value)} />
      </div>
      {show.map((k) => <Select key={k} label={OPTIONS[k].label} value={value[k as keyof Filters]} onChange={(v) => set(k as keyof Filters, v)} options={OPTIONS[k].options} />)}
      {sorts && <Select label="Sort" value={value.sort} onChange={(v) => set("sort", v)} options={[["newest", "Newest first"], ["oldest", "Oldest first"], ["urgency", "Highest urgency"], ["confidence", "Highest confidence"], ["confidence_asc", "Lowest confidence"]]} />}
      {dirty && <Button variant="ghost" size="sm" onClick={() => onChange({ ...EMPTY, sort: value.sort })}><X className="h-3.5 w-3.5" />Clear</Button>}
    </div>
  );
}
export { LANGUAGE };
