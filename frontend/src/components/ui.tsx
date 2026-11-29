import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { AlertTriangle, CheckCircle2, Inbox, Loader2, X, XCircle } from "lucide-react";
import { CATEGORY, URGENCY, VERIFICATION } from "../lib/format";
import type { Category, Urgency, Verification } from "../lib/types";

export const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(" ");

export function Card({ children, className, pad = true }: { children: ReactNode; className?: string; pad?: boolean }) {
  return <section className={cx("min-w-0 rounded-xl border border-line bg-white shadow-[0_1px_2px_rgba(15,27,51,.04)]", pad && "p-5", className)}>{children}</section>;
}
export function CardHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="mb-4 flex items-start justify-between gap-3">
      <div>
        <h3 className="text-[15px] font-semibold tracking-tight text-ink">{title}</h3>
        {subtitle && <p className="mt-0.5 text-xs text-muted">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}
export function PageHeader({ title, description, actions }: { title: string; description?: string; actions?: ReactNode }) {
  return (
    <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-ink">{title}</h1>
        {description && <p className="mt-1 max-w-3xl text-sm text-muted">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  );
}

export function Badge({ children, className, title }: { children: ReactNode; className?: string; title?: string }) {
  return <span title={title} className={cx("inline-flex items-center gap-1 whitespace-nowrap rounded-md px-2 py-0.5 text-[11px] font-semibold", className)}>{children}</span>;
}
export const UrgencyBadge = ({ u }: { u: Urgency }) => (
  <Badge className={URGENCY[u].bg}><span className="h-1.5 w-1.5 rounded-full" style={{ background: URGENCY[u].color }} />{URGENCY[u].label}</Badge>
);
export const CategoryBadge = ({ c }: { c: Category }) => <Badge className={CATEGORY[c].bg}>{CATEGORY[c].label}</Badge>;
export const VerificationBadge = ({ v }: { v: Verification }) => <Badge className={VERIFICATION[v].bg}>{VERIFICATION[v].label}</Badge>;
export const SimBadge = () => (
  <Badge className="bg-violet-50 text-violet-700 ring-1 ring-violet-200" title="Demonstration data - not a real social media post">SIMULATED</Badge>
);

export function StatCard({ label, value, icon, tone = "slate", hint, onClick }: {
  label: string; value: ReactNode; icon: ReactNode; tone?: "red" | "orange" | "yellow" | "blue" | "green" | "slate" | "violet"; hint?: string; onClick?: () => void;
}) {
  const tones = { red: "bg-red-50 text-red-600", orange: "bg-orange-50 text-orange-600", yellow: "bg-yellow-50 text-yellow-700", blue: "bg-blue-50 text-blue-600", green: "bg-green-50 text-green-600", slate: "bg-slate-100 text-slate-600", violet: "bg-violet-50 text-violet-600" };
  const Tag = onClick ? "button" : "div";
  return (
    <Tag onClick={onClick} className={cx("group rounded-xl border border-line bg-white p-4 text-left shadow-[0_1px_2px_rgba(15,27,51,.04)]", onClick && "transition hover:border-slate-300 hover:shadow-md")}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-muted">{label}</span>
        <span className={cx("grid h-8 w-8 place-items-center rounded-lg", tones[tone])}>{icon}</span>
      </div>
      <div className="mt-2 text-[28px] font-semibold leading-none tracking-tight tabular-nums">{value}</div>
      {hint && <div className="mt-1.5 text-[11px] text-muted">{hint}</div>}
    </Tag>
  );
}

export function Spinner({ className }: { className?: string }) { return <Loader2 className={cx("animate-spin text-muted", className ?? "h-5 w-5")} />; }
export function Loading({ label = "Loading…" }: { label?: string }) {
  return <div className="flex items-center justify-center gap-2 py-16 text-sm text-muted"><Spinner />{label}</div>;
}
export function Skeleton({ className }: { className?: string }) { return <div className={cx("animate-pulse rounded-lg bg-slate-200/70", className)} />; }

export function EmptyState({ title, text, action }: { title: string; text?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-white/60 px-6 py-14 text-center">
      <div className="mb-3 grid h-11 w-11 place-items-center rounded-full bg-slate-100 text-slate-500"><Inbox className="h-5 w-5" /></div>
      <p className="text-sm font-semibold">{title}</p>
      {text && <p className="mt-1 max-w-sm text-xs text-muted">{text}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="flex flex-col items-center rounded-xl border border-red-200 bg-red-50 px-6 py-10 text-center">
      <AlertTriangle className="mb-2 h-6 w-6 text-red-500" />
      <p className="text-sm font-semibold text-red-800">Something went wrong</p>
      <p className="mt-1 max-w-md text-xs text-red-700">{message}</p>
      {onRetry && <Button variant="secondary" className="mt-4" onClick={onRetry}>Try again</Button>}
    </div>
  );
}

export function Button({ variant = "primary", size = "md", className, ...p }: React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "danger" | "ghost" | "success"; size?: "sm" | "md" }) {
  const v = {
    primary: "bg-navy-800 text-white hover:bg-navy-700 disabled:bg-slate-300",
    secondary: "border border-line bg-white text-ink hover:bg-slate-50 disabled:text-slate-400",
    danger: "bg-red-600 text-white hover:bg-red-700 disabled:bg-slate-300",
    success: "bg-emerald-600 text-white hover:bg-emerald-700 disabled:bg-slate-300",
    ghost: "text-muted hover:bg-slate-100 hover:text-ink",
  }[variant];
  return <button {...p} className={cx("inline-flex items-center justify-center gap-1.5 rounded-lg font-medium transition focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-400 disabled:cursor-not-allowed", size === "sm" ? "px-2.5 py-1.5 text-xs" : "px-3.5 py-2 text-sm", v, className)} />;
}

const field = "w-full rounded-lg border border-line bg-white px-3 py-2 text-sm text-ink placeholder:text-slate-400 focus:border-blue-400 focus:outline-none focus:ring-2 focus:ring-blue-100";
export const Input = (p: React.InputHTMLAttributes<HTMLInputElement>) => <input {...p} className={cx(field, p.className)} />;
export const Textarea = (p: React.TextareaHTMLAttributes<HTMLTextAreaElement>) => <textarea {...p} className={cx(field, "resize-y", p.className)} />;
export function Select({ value, onChange, options, className, label }: { value: string; onChange: (v: string) => void; options: [string, string][]; className?: string; label?: string }) {
  return (
    <select aria-label={label} value={value} onChange={(e) => onChange(e.target.value)} className={cx(field, "w-auto cursor-pointer pr-8", className)}>
      {options.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
    </select>
  );
}
export function Field({ label, children, hint }: { label: string; children: ReactNode; hint?: string }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-medium text-ink">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-[11px] text-muted">{hint}</span>}
    </label>
  );
}

export function Segmented<T extends string>({ value, onChange, options }: { value: T; onChange: (v: T) => void; options: [T, string][] }) {
  return (
    <div className="inline-flex rounded-lg border border-line bg-slate-100 p-0.5">
      {options.map(([v, l]) => (
        <button key={v} onClick={() => onChange(v)} className={cx("rounded-md px-3 py-1 text-xs font-medium transition", value === v ? "bg-white text-ink shadow-sm" : "text-muted hover:text-ink")}>{l}</button>
      ))}
    </div>
  );
}

export function Modal({ open, onClose, title, children, width = "max-w-lg" }: { open: boolean; onClose: () => void; title: string; children: ReactNode; width?: string }) {
  useEffect(() => {
    if (!open) return;
    const h = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", h);
    return () => window.removeEventListener("keydown", h);
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-[1000] grid place-items-center overflow-y-auto bg-navy-950/50 p-4 backdrop-blur-[2px]" onMouseDown={onClose}>
      <div role="dialog" aria-modal="true" aria-label={title} className={cx("fade-in w-full rounded-2xl bg-white shadow-2xl", width)} onMouseDown={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between border-b border-line px-5 py-3.5">
          <h2 className="text-base font-semibold">{title}</h2>
          <button onClick={onClose} aria-label="Close" className="rounded-md p-1 text-muted hover:bg-slate-100"><X className="h-4 w-4" /></button>
        </div>
        <div className="p-5">{children}</div>
      </div>
    </div>
  );
}
export function Drawer({ open, onClose, title, children }: { open: boolean; onClose: () => void; title: string; children: ReactNode }) {
  useEffect(() => {
    if (!open) return;
    const h = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", h);
    return () => window.removeEventListener("keydown", h);
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-[900] bg-navy-950/40" onMouseDown={onClose}>
      <aside role="dialog" aria-label={title} className="slide-in absolute right-0 top-0 flex h-full w-full max-w-xl flex-col bg-white shadow-2xl" onMouseDown={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between border-b border-line px-5 py-3.5">
          <h2 className="text-base font-semibold">{title}</h2>
          <button onClick={onClose} aria-label="Close" className="rounded-md p-1 text-muted hover:bg-slate-100"><X className="h-4 w-4" /></button>
        </div>
        <div className="flex-1 overflow-y-auto p-5">{children}</div>
      </aside>
    </div>
  );
}

export function ConfidenceBar({ value, label = "AI confidence" }: { value: number; label?: string }) {
  const color = value >= 0.75 ? "bg-emerald-500" : value >= 0.55 ? "bg-amber-500" : "bg-red-400";
  return (
    <div className="flex items-center gap-2" title={`${label}: ${(value * 100).toFixed(0)}% - a model estimate, not a confirmed fact`}>
      <div className="h-1.5 w-16 overflow-hidden rounded-full bg-slate-200"><div className={cx("h-full rounded-full", color)} style={{ width: `${Math.round(value * 100)}%` }} /></div>
      <span className="text-[11px] font-medium tabular-nums text-muted">{Math.round(value * 100)}%</span>
    </div>
  );
}

export function Pagination({ total, limit, offset, onChange }: { total: number; limit: number; offset: number; onChange: (o: number) => void }) {
  if (total <= limit) return null;
  const page = Math.floor(offset / limit) + 1, pages = Math.ceil(total / limit);
  return (
    <div className="mt-4 flex items-center justify-between text-xs text-muted">
      <span>Showing {offset + 1}–{Math.min(offset + limit, total)} of {total}</span>
      <div className="flex items-center gap-2">
        <Button size="sm" variant="secondary" disabled={page <= 1} onClick={() => onChange(offset - limit)}>Previous</Button>
        <span>Page {page} / {pages}</span>
        <Button size="sm" variant="secondary" disabled={page >= pages} onClick={() => onChange(offset + limit)}>Next</Button>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- toasts
type Toast = { id: number; kind: "ok" | "error"; text: string };
const ToastCtx = createContext<(kind: Toast["kind"], text: string) => void>(() => {});
export const useToast = () => useContext(ToastCtx);
export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Toast[]>([]);
  const push = useCallback((kind: Toast["kind"], text: string) => {
    const id = Date.now() + Math.random();
    setItems((x) => [...x, { id, kind, text }]);
    setTimeout(() => setItems((x) => x.filter((t) => t.id !== id)), 4500);
  }, []);
  return (
    <ToastCtx.Provider value={push}>
      {children}
      <div className="pointer-events-none fixed bottom-4 right-4 z-[2000] flex w-80 flex-col gap-2">
        {items.map((t) => (
          <div key={t.id} className="slide-in pointer-events-auto flex items-start gap-2 rounded-xl border border-line bg-white p-3 text-sm shadow-lg">
            {t.kind === "ok" ? <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" /> : <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-600" />}
            <span>{t.text}</span>
          </div>
        ))}
      </div>
    </ToastCtx.Provider>
  );
}
