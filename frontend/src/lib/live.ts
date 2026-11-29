import { useEffect, useRef, useState } from "react";
import { API_URL } from "./api";

/** One shared WebSocket; components subscribe to "something changed" events. */
type Listener = (msg: { type: string; [k: string]: unknown }) => void;
const listeners = new Set<Listener>();
const statusListeners = new Set<(s: boolean) => void>();
let socket: WebSocket | null = null;
let connected = false;
let retry = 0;
let started = false;

function setConnected(v: boolean) { connected = v; statusListeners.forEach((l) => l(v)); }

function open() {
  const url = API_URL.replace(/^http/, "ws") + "/ws";
  try { socket = new WebSocket(url); } catch { schedule(); return; }
  socket.onopen = () => { retry = 0; setConnected(true); };
  socket.onmessage = (e) => { try { const m = JSON.parse(e.data); listeners.forEach((l) => l(m)); } catch { /* ignore */ } };
  socket.onclose = () => { setConnected(false); schedule(); };
  socket.onerror = () => socket?.close();
}
function schedule() { retry = Math.min(retry + 1, 6); setTimeout(open, 1000 * 2 ** retry); }
function ensureStarted() { if (!started) { started = true; open(); setInterval(() => socket?.readyState === 1 && socket.send("ping"), 25000); } }

export function useLiveStatus(): boolean {
  const [on, setOn] = useState(connected);
  useEffect(() => { ensureStarted(); statusListeners.add(setOn); setOn(connected); return () => { statusListeners.delete(setOn); }; }, []);
  return on;
}

/** Call `cb` (debounced) whenever the backend reports new/changed data. */
export function useLiveRefresh(cb: () => void, types: string[] = ["post", "verification", "import", "simulation"]) {
  const ref = useRef(cb);
  ref.current = cb;
  useEffect(() => {
    ensureStarted();
    let t: ReturnType<typeof setTimeout> | undefined;
    const l: Listener = (m) => { if (types.includes(m.type)) { clearTimeout(t); t = setTimeout(() => ref.current(), 600); } };
    listeners.add(l);
    return () => { listeners.delete(l); clearTimeout(t); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
}
