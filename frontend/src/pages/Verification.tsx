import { useState } from "react";
import { AlertOctagon, ShieldCheck } from "lucide-react";
import PostFeed from "../components/PostFeed";
import { Card, PageHeader, Segmented } from "../components/ui";
import { useApi } from "../lib/hooks";

type Queue = "unverified" | "under_review" | "verified" | "rejected";

export default function Verification() {
  const [queue, setQueue] = useState<Queue>("unverified");
  const ov = useApi<{ cards: Record<string, number> }>("/api/stats/overview");
  const c = ov.data?.cards;
  return (
    <>
      <PageHeader title="Verification Center" description="The AI predicts; people confirm. Nothing is marked verified automatically. Open a report, record the basis for your decision (e.g. a call to the control room), then verify or reject it."
        actions={<Segmented<Queue> value={queue} onChange={setQueue} options={[["unverified", "Unverified"], ["under_review", "Under review"], ["verified", "Verified"], ["rejected", "Rejected"]]} />} />
      <div className="mb-5 grid gap-3 md:grid-cols-2">
        <Card className="flex items-start gap-3 border-rose-200 bg-rose-50/60">
          <AlertOctagon className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" />
          <div className="text-sm"><b className="text-rose-800">{c?.unverified_casualty_reports ?? "—"} casualty / missing-person claims</b> are still unconfirmed. Treat them as unverified rumours until a reviewer checks the source.</div>
        </Card>
        <Card className="flex items-start gap-3 border-emerald-200 bg-emerald-50/60">
          <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
          <div className="text-sm"><b className="text-emerald-800">{c?.verified ?? "—"} verified</b> · {c?.unverified ?? "—"} awaiting review · {c?.rejected ?? "—"} rejected. Every decision is stored with who made it, when and why.</div>
        </Card>
      </div>
      <PostFeed key={queue} fixed={{ verification: queue }} show={["category", "disaster_type", "urgency", "language", "casualty", "needs_review", "simulated"]}
        initial={{ sort: "urgency" } as never} />
    </>
  );
}
