import { qs } from "./api";

export interface Filters {
  search: string; category: string; disaster_type: string; urgency: string; verification: string;
  language: string; need: string; simulated: string; sort: string; needs_review: string; casualty: string;
}
export const EMPTY: Filters = { search: "", category: "all", disaster_type: "all", urgency: "all", verification: "all", language: "all", need: "all", simulated: "all", sort: "newest", needs_review: "all", casualty: "all" };

export function filtersQuery(f: Partial<Filters>, extra: Record<string, string | number | boolean | undefined> = {}) {
  const { simulated, needs_review, casualty, ...rest } = f;
  return qs({ ...rest, simulated: simulated === "real" ? "false" : simulated === "sim" ? "true" : undefined,
    needs_review: needs_review === "yes" ? "true" : undefined, casualty: casualty === "yes" ? "true" : undefined, ...extra });
}
