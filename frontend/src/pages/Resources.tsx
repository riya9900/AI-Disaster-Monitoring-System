import { Boxes, Droplets, HeartPulse, Home, LifeBuoy, Ship, Soup, Truck, Zap, Shirt } from "lucide-react";
import { useState } from "react";
import PostFeed from "../components/PostFeed";
import { Card, ErrorState, Loading, PageHeader, StatCard } from "../components/ui";
import { NEED } from "../lib/format";
import { useApi } from "../lib/hooks";

const ICONS: Record<string, React.ReactNode> = {
  food: <Soup className="h-4 w-4" />, water: <Droplets className="h-4 w-4" />, medicine: <HeartPulse className="h-4 w-4" />, medical_team: <HeartPulse className="h-4 w-4" />,
  shelter: <Home className="h-4 w-4" />, rescue: <LifeBuoy className="h-4 w-4" />, boat: <Ship className="h-4 w-4" />, clothing: <Shirt className="h-4 w-4" />,
  transport: <Truck className="h-4 w-4" />, power: <Zap className="h-4 w-4" />,
};

export default function Resources() {
  const { data, error, loading, reload } = useApi<{ total_offers: number; by_type: Record<string, number> }>("/api/stats/resources");
  const [need, setNeed] = useState("all");
  return (
    <>
      <PageHeader title="Resource Offers" description="Posts offering food, drinking water, medicines, medical teams, shelter, boats and other help. Offers are AI-detected from public posts — contact details must be confirmed before anyone relies on them." />
      {loading && !data ? <Loading /> : error ? <ErrorState message={error} onRetry={reload} /> : (
        <div className="mb-6 grid grid-cols-2 gap-3 md:grid-cols-4 xl:grid-cols-6">
          <StatCard label="Total offers" value={data?.total_offers ?? 0} icon={<Boxes className="h-4 w-4" />} tone="green" onClick={() => setNeed("all")} />
          {["food", "water", "medicine", "medical_team", "shelter", "boat", "transport", "clothing", "power"].map((k) => (
            <StatCard key={k} label={NEED[k]} value={data?.by_type[k] ?? 0} icon={ICONS[k]} tone={need === k ? "blue" : "slate"} onClick={() => setNeed(need === k ? "all" : k)} />
          ))}
        </div>
      )}
      <Card pad={false} className="border-0 bg-transparent shadow-none">
        <PostFeed key={need} fixed={{ category: "resource_offer" }} initial={{ need }} show={["disaster_type", "verification", "language", "need", "simulated"]} />
      </Card>
    </>
  );
}
