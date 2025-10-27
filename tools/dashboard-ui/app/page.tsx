import { SidebarShell } from "@/components/sidebar-shell";
import { StatsCard } from "@/components/stats-card";

async function getData() {
  const [overviewRes, activityRes] = await Promise.all([
    fetch("/api/overview", { cache: "no-store" }),
    fetch("/api/activity", { cache: "no-store" }),
  ])
  const overview = overviewRes.ok ? await overviewRes.json() : null
  const activity = activityRes.ok ? await activityRes.json() : { items: [] }
  return { overview, activity }
}

export default async function Home() {
  const { overview, activity } = await getData()
  return (
    <SidebarShell>
      <section className="grid gap-4 p-6 md:grid-cols-2 lg:grid-cols-4" aria-labelledby="stats-heading">
        <h2 id="stats-heading" className="sr-only">Overview statistics</h2>
        <StatsCard title="Total Queries" value={overview ? overview.totals.queries.toLocaleString() : "—"} hint="All queries" />
        <StatsCard title="Success Rate" value={overview ? `${Math.round(overview.successRate*100)}%` : "—"} hint="Successful / total" />
        <StatsCard title="P95 Latency" value={overview ? `${Math.round(overview.latency.p95)}ms` : "—"} hint="Percentile 95" />
        <StatsCard title="Errors" value={overview ? overview.totals.errors.toLocaleString() : "—"} hint="Total errors" />
      </section>
      <section className="p-6 pt-0" aria-labelledby="recent-heading">
        <h2 id="recent-heading" className="text-title font-semibold">Recent activity</h2>
        <div className="mt-3 overflow-x-auto rounded-md border border-border bg-card">
          <table role="table" className="w-full text-sm">
            <thead>
              <tr>
                <th scope="col" className="px-4 py-2 text-left">Time</th>
                <th scope="col" className="px-4 py-2 text-left">Query</th>
                <th scope="col" className="px-4 py-2 text-left">Model</th>
                <th scope="col" className="px-4 py-2 text-right">Latency</th>
              </tr>
            </thead>
            <tbody>
              {activity?.items?.length ? activity.items.map((it: { id: string; ts: number; kind: string; payload?: { query?: string; model_used?: string; total_time_ms?: number } }) => (
                <tr key={it.id} className="border-t border-border">
                  <th scope="row" className="px-4 py-2 font-medium">{new Date(it.ts).toLocaleString()}</th>
                  <td className="px-4 py-2 truncate max-w-[420px]">{it.payload?.query ?? it.kind}</td>
                  <td className="px-4 py-2">{it.payload?.model_used ?? "—"}</td>
                  <td className="px-4 py-2 text-right">{typeof it.payload?.total_time_ms === "number" ? `${Math.round(it.payload.total_time_ms)}ms` : "—"}</td>
                </tr>
              )) : (
                <tr>
                  <td colSpan={4} className="px-4 py-4 text-muted-foreground">No recent activity</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </SidebarShell>
  );
}
