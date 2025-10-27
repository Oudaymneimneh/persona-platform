"use client";

import { SidebarShell } from "@/components/sidebar-shell";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { useRef, useState } from "react";
import { toast } from "sonner";

export default function QueryTestingPage() {
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(false)
  const abortRef = useRef<AbortController | null>(null)
  return (
    <SidebarShell>
      <div className="p-6 space-y-4">
        <div className="text-lg font-medium">Query Testing</div>
        <div className="flex gap-2 max-w-2xl">
          <Input placeholder="Ask Marcus…" value={q} onChange={(e) => setQ(e.target.value)} />
          <Button
            aria-label="Run query"
            disabled={loading}
            onClick={async () => {
              if (!q) return toast.warning("Enter a question");
              setLoading(true)
              const ac = new AbortController()
              abortRef.current = ac
              try {
                const res = await fetch("/api/query", {
                  method: "POST",
                  body: JSON.stringify({ query: q }),
                  headers: { "Content-Type": "application/json" },
                  signal: ac.signal,
                })
                const json = await res.json()
                if (json.status === "ok") {
                  toast.success("Completed")
                } else {
                  toast.error(json.error ?? "Query failed")
                }
              } catch (e) {
                // @ts-expect-error optional name property on unknown
                if (e?.name === "AbortError") {
                  toast("Cancelled")
                } else {
                  const msg = e instanceof Error ? e.message : "Request failed"
                  toast.error(msg)
                }
              } finally {
                setLoading(false)
              }
            }}
          >
            {loading ? "Running…" : "Run"}
          </Button>
          <Button
            variant="outline"
            aria-label="Cancel query"
            onClick={() => {
              abortRef.current?.abort()
            }}
          >
            Cancel
          </Button>
        </div>
      </div>
    </SidebarShell>
  );
}


