import { AlertOctagon, Clock, Languages, MapPin, Users } from "lucide-react";
import { DISASTER, LANGUAGE, NEED, fullTime, sourceLabel, timeAgo } from "../lib/format";
import type { Post } from "../lib/types";
import { Badge, CategoryBadge, ConfidenceBar, SimBadge, UrgencyBadge, VerificationBadge, cx } from "./ui";

export function LocationTag({ post }: { post: Pick<Post, "location_name" | "location_precision"> }) {
  if (!post.location_name) return <span className="inline-flex items-center gap-1 text-slate-400"><MapPin className="h-3.5 w-3.5" />No location identified</span>;
  const note = post.location_precision === "state" ? " · state-level" : post.location_precision === "unresolved" ? " · not on map" : "";
  return <span className="inline-flex items-center gap-1"><MapPin className="h-3.5 w-3.5 text-slate-400" />{post.location_name}<span className="text-slate-400">{note}</span></span>;
}

export default function PostCard({ post, onOpen, compact }: { post: Post; onOpen: (p: Post) => void; compact?: boolean }) {
  const needs = post.needs.filter((n) => n.kind !== "mention");
  return (
    <article onClick={() => onOpen(post)} tabIndex={0} onKeyDown={(e) => e.key === "Enter" && onOpen(post)}
      className="group cursor-pointer rounded-xl border border-line bg-white p-4 shadow-[0_1px_2px_rgba(15,27,51,.04)] transition hover:border-slate-300 hover:shadow-md focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-400">
      <div className="flex flex-wrap items-center gap-1.5">
        <CategoryBadge c={post.category} />
        {post.category !== "resource_offer" && <UrgencyBadge u={post.urgency} />}
        {post.disaster_type && <Badge className="bg-slate-100 text-slate-700">{DISASTER[post.disaster_type] ?? post.disaster_type}</Badge>}
        <VerificationBadge v={post.verification_status} />
        {post.is_simulated && <SimBadge />}
        {post.casualty_mentioned && (
          <Badge className="bg-rose-50 text-rose-700 ring-1 ring-rose-200" title="Casualty / missing-person claims are never treated as fact until a reviewer confirms them">
            <AlertOctagon className="h-3 w-3" />Casualty claim{post.casualty_count ? ` (${post.casualty_count})` : ""} · unconfirmed
          </Badge>
        )}
        {post.needs_review && <Badge className="bg-amber-50 text-amber-800">Low confidence</Badge>}
        <span className="ml-auto text-[11px] text-muted" title={fullTime(post.posted_at)}>#{post.id} · {timeAgo(post.posted_at)}</span>
      </div>
      <p className={cx("mt-2.5 whitespace-pre-line text-[14.5px] leading-relaxed text-ink", compact && "line-clamp-2")} lang={post.language}>{post.text}</p>
      {!compact && needs.length > 0 && (
        <div className="mt-2.5 flex flex-wrap gap-1.5">
          {needs.map((n) => (
            <Badge key={n.need_type} className={n.kind === "offer" ? "bg-green-50 text-green-700" : "bg-slate-100 text-slate-700"}>{n.kind === "offer" ? "Offers " : "Needs "}{NEED[n.need_type] ?? n.need_type}</Badge>
          ))}
        </div>
      )}
      <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1.5 text-xs text-muted">
        <LocationTag post={post} />
        <span className="inline-flex items-center gap-1"><Languages className="h-3.5 w-3.5 text-slate-400" />{LANGUAGE[post.language] ?? post.language}</span>
        <span className="inline-flex items-center gap-1"><Clock className="h-3.5 w-3.5 text-slate-400" />{sourceLabel(post.source, post.is_simulated)}</span>
        {post.affected_count != null && <span className="inline-flex items-center gap-1"><Users className="h-3.5 w-3.5 text-slate-400" />{post.affected_count.toLocaleString("en-IN")} people stated</span>}
        <span className="ml-auto"><ConfidenceBar value={post.confidence} /></span>
      </div>
    </article>
  );
}
