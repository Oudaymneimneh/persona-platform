import { SidebarShell } from "@/components/sidebar-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

type Overview = {
  totals: { events: number; queries: number; errors: number; users?: number }
  latency: { p50: number; p95: number; p99: number }
  successRate: number
}

type ActivityItem = { id: string; ts: number; kind: string; payload?: { model_used?: string } }

async function getData() {
  const [o, a] = await Promise.all([
    fetch("/api/overview", { cache: "no-store" }),
    fetch("/api/activity?limit=100", { cache: "no-store" })
  ])
  const overview: Overview | null = o.ok ? await o.json() : null
  const activity: { items: ActivityItem[] } = a.ok ? await a.json() : { items: [] }
  return { overview, activity }
}

export default async function MetricsPage() {
  const { overview, activity } = await getData()
  // Derive simple model usage from recent activity
  const usage = new Map<string, number>()
  for (const it of activity.items) {
    const m = it.payload?.model_used
    if (m) usage.set(m, (usage.get(m) ?? 0) + 1)
  }
  return (
    <SidebarShell>
      <section className="grid gap-4 p-6 md:grid-cols-4" aria-labelledby="kpi-heading">
        <h2 id="kpi-heading" className="sr-only">Key metrics</h2>
        <Card><CardHeader><CardTitle>Total Queries</CardTitle></CardHeader><CardContent className="text-3xl font-semibold">{overview ? overview.totals.queries.toLocaleString() : "—"}</CardContent></Card>
        <Card><CardHeader><CardTitle>Success Rate</CardTitle></CardHeader><CardContent className="text-3xl font-semibold">{overview ? `${Math.round(overview.successRate*100)}%` : "—"}</CardContent></Card>
        <Card><CardHeader><CardTitle>P95 Latency</CardTitle></CardHeader><CardContent className="text-3xl font-semibold">{overview ? `${Math.round(overview.latency.p95)}ms` : "—"}</CardContent></Card>
        <Card><CardHeader><CardTitle>Errors</CardTitle></CardHeader><CardContent className="text-3xl font-semibold">{overview ? overview.totals.errors.toLocaleString() : "—"}</CardContent></Card>
      </section>
      <section className="grid gap-4 p-6 pt-0 md:grid-cols-2" aria-labelledby="tables-heading">
        <h2 id="tables-heading" className="sr-only">Analytics tables</h2>
        <Card>
          <CardHeader><CardTitle>Latency Percentiles</CardTitle></CardHeader>
          <CardContent>
            <table role="table" className="w-full text-sm">
              <thead>
                <tr>
                  <th scope="col" className="text-left px-4 py-2">Percentile</th>
                  <th scope="col" className="text-right px-4 py-2">Latency (ms)</th>
                </tr>
              </thead>
              <tbody>
                {overview ? [
                  ["P50", overview.latency.p50],
                  ["P95", overview.latency.p95],
                  ["P99", overview.latency.p99],
                ].map(([k,v]) => (
                  <tr key={k as string} className="border-t border-border">
                    <th scope="row" className="px-4 py-2">{k as string}</th>
                    <td className="px-4 py-2 text-right">{Math.round(v as number)}</td>
                  </tr>
                )) : (
                  <tr><td colSpan={2} className="px-4 py-4 text-muted-foreground">No data</td></tr>
                )}
              </tbody>
            </table>
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Model Usage (recent)</CardTitle></CardHeader>
          <CardContent>
            <table role="table" className="w-full text-sm">
              <thead>
                <tr>
                  <th scope="col" className="text-left px-4 py-2">Model</th>
                  <th scope="col" className="text-right px-4 py-2">Queries</th>
                </tr>
              </thead>
              <tbody>
                {usage.size ? Array.from(usage.entries()).map(([m,c]) => (
                  <tr key={m} className="border-t border-border">
                    <th scope="row" className="px-4 py-2">{m}</th>
                    <td className="px-4 py-2 text-right">{c}</td>
                  </tr>
                )) : (
                  <tr><td colSpan={2} className="px-4 py-4 text-muted-foreground">No recent usage</td></tr>
                )}
              </tbody>
            </table>
          </CardContent>
        </Card>
      </section>
    </SidebarShell>
  )
}



