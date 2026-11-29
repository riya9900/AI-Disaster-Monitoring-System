export type Category = "rescue_request" | "resource_offer" | "general_update" | "irrelevant";
export type Urgency = "critical" | "high" | "medium" | "low";
export type Verification = "unverified" | "under_review" | "verified" | "rejected";

export interface Loc { name: string; state: string | null; lat: number | null; lon: number | null; precision: string; confidence: number; is_primary: boolean }
export interface Need { need_type: string; kind: string; evidence: string[] }

export interface Post {
  id: number; text: string; source: string; author_handle: string; is_simulated: boolean; scenario: string | null;
  posted_at: string; created_at: string; language: string; language_confidence: number; is_relevant: boolean;
  category: Category; category_probs: Record<string, number>; disaster_type: string | null; disaster_type_confidence: number;
  urgency: Urgency; urgency_score: number; urgency_signals: string[]; confidence: number; needs_review: boolean;
  affected_count: number | null; casualty_mentioned: boolean; casualty_count: number | null; analysis_notes: string[];
  model_version: string; latency_ms: number; location_name: string | null; location_state: string | null;
  lat: number | null; lon: number | null; location_precision: string | null; is_duplicate: boolean;
  duplicate_of_id: number | null; duplicate_similarity: number | null; verification_status: Verification;
  verification_note: string; verified_by: string | null; verified_at: string | null; locations: Loc[]; needs: Need[];
}
export interface PostList { items: Post[]; total: number; limit: number; offset: number }
export interface User { id: number; email: string; name: string; role: "admin" | "reviewer" | "viewer" }

export interface Overview {
  cards: Record<string, number>;
  timeline: { hour: string; rescue_request: number; resource_offer: number; general_update: number }[];
  priority_distribution: Record<string, number>; disaster_types: Record<string, number>;
  category_distribution: Record<string, number>; top_locations: { name: string; count: number; critical: number }[];
  recent_reports: Post[]; activity: { type: string; at: string; post_id: number; text: string; detail: string }[];
  has_simulated: boolean;
}
export interface MapMarker {
  id: number; lat: number; lon: number; category: Category; urgency: Urgency; disaster_type: string | null;
  location_name: string | null; precision: string; text: string; language: string; confidence: number;
  verification_status: Verification; posted_at: string; is_simulated: boolean; casualty_mentioned: boolean;
  affected_count: number | null; needs: string[];
}
export interface Settings { duplicate_threshold: number; low_confidence_threshold: number; enabled_languages: string[]; refresh_seconds: number; simulation_interval_seconds: number }
export interface Analysis {
  language: string; language_confidence: number; romanized: boolean; is_relevant: boolean; relevance_confidence: number;
  category: Category; category_probs: Record<string, number>; disaster_type: string | null; disaster_type_confidence: number;
  urgency: Urgency; urgency_score: number; urgency_signals: string[]; needs: { type: string; evidence: string[] }[];
  locations: { name: string; state: string | null; lat: number | null; lon: number | null; precision: string; confidence: number }[];
  affected_count: number | null; casualty_mentioned: boolean; casualty_count: number | null;
  overall_confidence: number; latency_ms: number; notes: string[]; model: string;
}
