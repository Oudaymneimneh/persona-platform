"use client";

import { useRef, useState } from "react";
import { SidebarShell } from "@/components/sidebar-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { toast } from "sonner";

export default function QueryTest() {
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState(false);
  const [output, setOutput] = useState<unknown>(null);
  const [announce, setAnnounce] = useState<string>("");
  const abortRef = useRef<AbortController | null>(null);

  const run = async () => {
    if (!query.trim()) { toast.warning("Enter a query"); return; }
    setBusy(true); setOutput(null); setAnnounce("");
    const ac = new AbortController();
    abortRef.current = ac;
    try {
      const res = await fetch("/api/query", { method:"POST", headers:{ "Content-Type":"application/json" }, body: JSON.stringify({ query }), signal: ac.signal });
      const data = await res.json();
      if (!res.ok || data.status === "error") throw new Error(data.error || "Query failed");
      setOutput(data.output);
      toast.success(`Done in ${data.latency_ms ?? "—"} ms`);
    } catch (e) {
      const isAbort = (e instanceof DOMException && e.name === "AbortError") || (typeof e === "object" && e !== null && "name" in e && (e as { name?: string }).name === "AbortError")
      if (isAbort) {
        setAnnounce("Cancelled");
        toast("Cancelled");
      } else {
        const msg = e instanceof Error ? e.message : "Failed"
        toast.error(msg);
      }
    } finally {
      setBusy(false);
    }
  };

  const cancel = () => {
    abortRef.current?.abort();
  };

  return (
    <SidebarShell>
      <section className="p-6 space-y-4" aria-labelledby="qtitle">
        <h1 id="qtitle" className="text-display font-semibold">Query testing</h1>
        <div className="flex gap-4 items-end max-w-3xl">
          <div className="flex-1">
            <Label htmlFor="q">Query</Label>
            <Input id="q" value={query} onChange={e=>setQuery(e.target.value)} placeholder="e.g. summarize last 10 errors" />
          </div>
          <Button onClick={run} disabled={busy} aria-busy={busy} aria-label="Run query">{busy ? "Running…" : "Run"}</Button>
          <Button variant="outline" onClick={cancel} aria-label="Cancel request">Cancel</Button>
        </div>
        {announce && (
          <div role="status" aria-live="assertive" className="text-sm text-muted-foreground">{announce}</div>
        )}
        {output !== null && output !== undefined && (
          <div className="mt-6" role="region" aria-live="polite" aria-label="Query output">
            <pre className="p-4 rounded-md bg-muted/50 overflow-auto text-sm">{typeof output === "string" ? output : JSON.stringify(output, null, 2)}</pre>
          </div>
        )}
      </section>
    </SidebarShell>
  );
}


