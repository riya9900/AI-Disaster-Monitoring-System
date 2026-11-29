import { useState } from "react";
import { api } from "../lib/api";
import type { Post } from "../lib/types";
import { Button, Field, Input, Modal, Textarea, useToast } from "./ui";

const SAMPLES = [
  "SOS! 12 people trapped on roof in Ludhiana, water rising fast. Need boat urgently",
  "लुधियाना में 20 लोग छत पर फंसे हैं, बच्चे और बुजुर्ग हैं, कृपया बचाओ",
  "ਜਲੰਧਰ ਵਿੱਚ ਹੜ੍ਹ ਕਾਰਨ 30 ਪਰਿਵਾਰ ਫਸੇ ਹਨ, ਖਾਣਾ ਅਤੇ ਪੀਣ ਵਾਲਾ ਪਾਣੀ ਚਾਹੀਦਾ ਹੈ",
];

export default function SubmitModal({ open, onClose, onDone }: { open: boolean; onClose: () => void; onDone: (p: Post) => void }) {
  const [text, setText] = useState("");
  const [handle, setHandle] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const toast = useToast();
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true); setErr("");
    try {
      const p = await api<Post>("/api/posts", { method: "POST", body: { text, author_handle: handle } });
      toast("ok", p.is_duplicate ? "Saved — flagged as a duplicate" : p.is_relevant ? `Processed: ${p.category.replace("_", " ")} · ${p.urgency}` : "Saved — filtered as not emergency-related");
      setText(""); onDone(p); onClose();
    } catch (ex) { setErr((ex as Error).message); } finally { setBusy(false); }
  };
  return (
    <Modal open={open} onClose={onClose} title="Submit a post for analysis" width="max-w-xl">
      <form onSubmit={submit} className="space-y-3">
        <p className="text-xs text-muted">Paste a public post (English, Hindi or Punjabi). It is analysed immediately and added to the dashboard as a <b>manual entry</b>.</p>
        <Field label="Post text"><Textarea required rows={4} minLength={5} maxLength={2000} value={text} onChange={(e) => setText(e.target.value)} placeholder="e.g. Water has entered our house in Patna, 6 people stuck, need a boat" /></Field>
        <div className="flex flex-wrap gap-1.5">{SAMPLES.map((s, i) => <button type="button" key={i} onClick={() => setText(s)} className="rounded-md bg-slate-100 px-2 py-1 text-[11px] text-slate-600 hover:bg-slate-200">Sample {["EN", "HI", "PA"][i]}</button>)}</div>
        <Field label="Author / source handle (optional)"><Input value={handle} maxLength={80} onChange={(e) => setHandle(e.target.value)} placeholder="@username" /></Field>
        {err && <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">{err}</p>}
        <div className="flex justify-end gap-2"><Button type="button" variant="secondary" onClick={onClose}>Cancel</Button><Button type="submit" disabled={busy || text.trim().length < 5}>{busy ? "Analysing…" : "Analyse & add"}</Button></div>
      </form>
    </Modal>
  );
}
