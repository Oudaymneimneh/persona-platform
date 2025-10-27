"use client";
import { SidebarShell } from "@/components/sidebar-shell";
import { StatsCard } from "@/components/stats-card";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useEffect, useState } from "react";
import type { Overview, RecentActivity, EventItem, QueryEventPayload } from "@/lib/types";
import { toast } from "sonner";

export default function OverviewPage() {
  const [overview, setOverview] = useState<Overview | null>(null)
  const [recent, setRecent] = useState<RecentActivity | null>(null)

  useEffect(() => {
    const load = async () => {
      try {
        const o = await fetch("/api/overview").then(r => r.json())
        setOverview(o)
      } catch {
        toast.error("Failed to load overview")
      }
      try {
        const r = await fetch("/api/recent?limit=10").then(r => r.json())
        setRecent(r)
      } catch {
        toast.error("Failed to load recent activity")
      }
    }
    load()
  }, [])

  return (
    <SidebarShell>
      <div className="grid gap-4 p-6 md:grid-cols-2 lg:grid-cols-4">
        <StatsCard title="Total Queries" value={overview ? overview.totals.queries.toLocaleString() : "—"} hint="All queries (success + failed)" />
        <StatsCard title="Success Rate" value={overview ? `${Math.round(overview.successRate*100)}%` : "—"} hint="Successful / total" />
        <StatsCard title="P95 Latency" value={overview ? `${Math.round(overview.latency.p95)}ms` : "—"} hint="Percentile 95" />
        <StatsCard title="Errors" value={overview ? overview.totals.errors.toLocaleString() : "—"} hint="Total errors" />
      </div>
      <div className="p-6 pt-0">
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Time</TableHead>
                  <TableHead>Query</TableHead>
                  <TableHead>Model</TableHead>
                  <TableHead className="text-right">Latency</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {recent?.items?.length ? recent.items.map((it: EventItem) => {
                  const p = (it.payload ?? {}) as QueryEventPayload
                  const model = p.model_used ?? "—"
                  const latency = typeof p.total_time_ms === "number" ? `${Math.round(p.total_time_ms)}ms` : "—"
                  const qtext = p.query ?? it.kind
                  return (
                  <TableRow key={it.id}>
                    <TableCell>{new Date(it.ts).toLocaleString()}</TableCell>
                    <TableCell className="truncate max-w-[420px]">{qtext}</TableCell>
                    <TableCell>{model}</TableCell>
                    <TableCell className="text-right">{latency}</TableCell>
                  </TableRow>
                )}) : (
                  <TableRow>
                    <TableCell colSpan={4} className="text-muted-foreground">No recent activity</TableCell>
                  </TableRow>
                )}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </SidebarShell>
  );
}


