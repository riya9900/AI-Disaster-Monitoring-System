import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api, getToken, login as apiLogin, setToken } from "./api";
import type { User } from "./types";
import { Button, Field, Input, Modal, useToast } from "../components/ui";

interface AuthCtx {
  user: User | null;
  canReview: boolean;
  isAdmin: boolean;
  logout: () => void;
  openLogin: () => void;
  /** Run `fn` if the user has the role, otherwise prompt for sign in / explain. */
  guard: (fn: () => void, role?: "reviewer" | "admin") => void;
}
const Ctx = createContext<AuthCtx>(null!);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [open, setOpen] = useState(false);
  const toast = useToast();

  useEffect(() => {
    if (getToken()) api<User>("/api/auth/me").then(setUser).catch(() => setToken(null));
    const h = () => { setUser(null); toast("error", "Your session expired. Please sign in again."); };
    window.addEventListener("dm-auth-expired", h);
    return () => window.removeEventListener("dm-auth-expired", h);
  }, [toast]);

  const logout = useCallback(() => { setToken(null); setUser(null); toast("ok", "Signed out"); }, [toast]);
  const canReview = !!user && (user.role === "reviewer" || user.role === "admin");
  const isAdmin = user?.role === "admin";
  const guard = useCallback((fn: () => void, role: "reviewer" | "admin" = "reviewer") => {
    if (!user) return setOpen(true);
    if (role === "admin" && user.role !== "admin") return toast("error", "This action needs an administrator account.");
    if (!canReview) return toast("error", "Your account is view-only.");
    fn();
  }, [user, canReview, toast]);

  return (
    <Ctx.Provider value={{ user, canReview, isAdmin, logout, openLogin: () => setOpen(true), guard }}>
      {children}
      <LoginModal open={open} onClose={() => setOpen(false)} onDone={(u) => { setUser(u); setOpen(false); toast("ok", `Signed in as ${u.email}`); }} />
    </Ctx.Provider>
  );
}

function LoginModal({ open, onClose, onDone }: { open: boolean; onClose: () => void; onDone: (u: User) => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true); setErr("");
    try { const r = await apiLogin(email.trim(), password); setToken(r.access_token); setPassword(""); onDone(r.user); }
    catch (ex) { setErr((ex as Error).message); }
    finally { setBusy(false); }
  };
  return (
    <Modal open={open} onClose={onClose} title="Sign in" width="max-w-sm">
      <form onSubmit={submit} className="space-y-3">
        <p className="text-xs text-muted">Viewing is open to everyone. Submitting posts, reviewing reports and changing settings need a reviewer or admin account.</p>
        <Field label="Email"><Input type="email" autoFocus required value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="username" /></Field>
        <Field label="Password"><Input type="password" required value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" /></Field>
        {err && <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">{err}</p>}
        <Button type="submit" disabled={busy} className="w-full">{busy ? "Signing in…" : "Sign in"}</Button>
        <p className="text-center text-[11px] text-muted">Local accounts are defined in <code className="rounded bg-slate-100 px-1">backend/.env</code></p>
      </form>
    </Modal>
  );
}
