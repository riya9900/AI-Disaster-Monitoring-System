import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { BarChart3, ClipboardCheck, Globe2, LayoutDashboard, LifeBuoy, LogIn, LogOut, Map as MapIcon, Menu, PackageOpen, Radio, Search, Settings, ShieldAlert, X } from "lucide-react";
import { useAuth } from "../lib/auth";
import { useLiveStatus } from "../lib/live";
import { cx, Badge, Button } from "./ui";

const NAV = [
  { group: "Command", items: [
    { to: "/", label: "Overview", icon: LayoutDashboard, end: true },
    { to: "/monitoring", label: "Live Monitoring", icon: Radio },
    { to: "/map", label: "Emergency Map", icon: MapIcon },
  ] },
  { group: "Operations", items: [
    { to: "/rescue", label: "Rescue Requests", icon: LifeBuoy },
    { to: "/resources", label: "Resource Offers", icon: PackageOpen },
    { to: "/needs", label: "Emergency Needs", icon: ShieldAlert },
  ] },
  { group: "Intelligence", items: [
    { to: "/verification", label: "Verification Center", icon: ClipboardCheck },
    { to: "/analytics", label: "Analytics & Reports", icon: BarChart3 },
    { to: "/multilingual", label: "Multilingual", icon: Globe2 },
  ] },
  { group: "System", items: [{ to: "/settings", label: "Settings", icon: Settings }] },
];
const TITLES: Record<string, string> = Object.fromEntries(NAV.flatMap((g) => g.items.map((i) => [i.to, i.label])));

function Sidebar({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <div className="flex h-full w-64 flex-col bg-navy-900 text-slate-300">
      <div className="flex items-center gap-3 px-5 py-5">
        <div className="grid h-9 w-9 place-items-center rounded-lg bg-gradient-to-br from-orange-500 to-red-600 text-white shadow-lg shadow-orange-900/30"><ShieldAlert className="h-5 w-5" /></div>
        <div className="leading-tight">
          <div className="text-[15px] font-semibold tracking-tight text-white">Disaster Monitor</div>
          <div className="text-[11px] text-slate-400">Emergency command center</div>
        </div>
      </div>
      <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-2" aria-label="Main">
        {NAV.map((g) => (
          <div key={g.group}>
            <div className="px-3 pb-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-slate-500">{g.group}</div>
            <div className="space-y-0.5">
              {g.items.map(({ to, label, icon: Icon, end }) => (
                <NavLink key={to} to={to} end={end} onClick={onNavigate}
                  className={({ isActive }) => cx("flex items-center gap-3 rounded-lg px-3 py-2 text-[13.5px] font-medium transition",
                    isActive ? "bg-white/10 text-white shadow-inner" : "text-slate-400 hover:bg-white/5 hover:text-slate-100")}>
                  <Icon className="h-[17px] w-[17px]" />{label}
                </NavLink>
              ))}
            </div>
          </div>
        ))}
      </nav>
      <div className="m-3 rounded-lg border border-white/10 bg-white/5 p-3 text-[11px] leading-relaxed text-slate-400">
        <span className="font-semibold text-slate-200">AI output is a prediction.</span> Casualty reports and rescue claims stay unverified until a reviewer confirms them.
      </div>
    </div>
  );
}

export default function Layout() {
  const [menu, setMenu] = useState(false);
  const live = useLiveStatus();
  const { user, openLogin, logout } = useAuth();
  const loc = useLocation();
  const nav = useNavigate();
  const [q, setQ] = useState("");
  useEffect(() => { setMenu(false); window.scrollTo(0, 0); }, [loc.pathname]);

  return (
    <div className="flex h-full">
      <aside className="hidden lg:block"><div className="fixed inset-y-0 left-0"><Sidebar /></div><div className="w-64" /></aside>
      {menu && (
        <div className="fixed inset-0 z-[1100] lg:hidden" onClick={() => setMenu(false)}>
          <div className="absolute inset-0 bg-navy-950/60" />
          <div className="slide-in absolute inset-y-0 left-0" onClick={(e) => e.stopPropagation()}>
            <Sidebar onNavigate={() => setMenu(false)} />
            <button aria-label="Close menu" className="absolute right-[-44px] top-3 rounded-full bg-white p-2 shadow" onClick={() => setMenu(false)}><X className="h-4 w-4" /></button>
          </div>
        </div>
      )}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-[500] flex items-center gap-3 border-b border-line bg-white/85 px-4 py-3 backdrop-blur lg:px-8">
          <button className="rounded-lg p-2 hover:bg-slate-100 lg:hidden" aria-label="Open menu" onClick={() => setMenu(true)}><Menu className="h-5 w-5" /></button>
          <div className="hidden text-sm font-medium text-muted sm:block">{TITLES[loc.pathname] ?? "Disaster Monitor"}</div>
          <form className="relative ml-auto max-w-sm flex-1 sm:ml-6" onSubmit={(e) => { e.preventDefault(); nav(`/monitoring?search=${encodeURIComponent(q)}`); }}>
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search posts, places…" aria-label="Search posts"
              className="w-full rounded-lg border border-line bg-slate-50 py-2 pl-9 pr-3 text-sm placeholder:text-slate-400 focus:border-blue-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-100" />
          </form>
          <Badge className={live ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-500"} title={live ? "Receiving live updates over WebSocket" : "Live connection offline - data refreshes by polling"}>
            <span className={cx("h-1.5 w-1.5 rounded-full", live ? "live-dot bg-emerald-500" : "bg-slate-400")} />{live ? "Live" : "Polling"}
          </Badge>
          {user ? (
            <div className="flex items-center gap-2">
              <div className="hidden text-right leading-tight md:block"><div className="text-xs font-medium">{user.name || user.email}</div><div className="text-[10px] uppercase tracking-wide text-muted">{user.role}</div></div>
              <Button variant="ghost" size="sm" onClick={logout} aria-label="Sign out"><LogOut className="h-4 w-4" /></Button>
            </div>
          ) : (
            <Button size="sm" onClick={openLogin}><LogIn className="h-3.5 w-3.5" />Sign in</Button>
          )}
        </header>
        <main className="mx-auto w-full max-w-[1500px] flex-1 px-4 py-6 lg:px-8"><Outlet /></main>
      </div>
    </div>
  );
}
