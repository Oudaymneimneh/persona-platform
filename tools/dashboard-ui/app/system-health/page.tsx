import { SidebarShell } from "@/components/sidebar-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

async function getHealth() {
  const res = await fetch("/api/health", { cache: "no-store" })
  if (!res.ok) return null
  return res.json()
}

export default async function SystemHealthPage() {
  const health = await getHealth()
  const repo = health?.repository
  const analytics = health?.analytics
  return (
    <SidebarShell>
      <section className="grid gap-4 p-6 md:grid-cols-2" aria-labelledby="health-heading">
        <h1 id="health-heading" className="sr-only">System Health</h1>
        <Card>
          <CardHeader>
            <CardTitle>Event Repository</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-1 text-sm">
              <div>Status: {repo?.reachable ? "✅ Healthy" : "❌ Unreachable"}</div>
              {repo?.event_count !== undefined && (<div>Events: {repo.event_count.toLocaleString()}</div>)}
              {repo?.storage_size_bytes !== undefined && (<div>DB size: {(repo.storage_size_bytes/1024/1024).toFixed(1)} MB</div>)}
              {repo?.wal_size_bytes !== undefined && (<div>WAL size: {(repo.wal_size_bytes/1024).toFixed(1)} KB</div>)}
              {repo?.db_path && (<div>Path: <code>{repo.db_path}</code></div>)}
              {repo?.last_write && (<div>Last write: {repo.last_write}</div>)}
              {repo?.last_read && (<div>Last read: {repo.last_read}</div>)}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Analytics Store</CardTitle>
          </CardHeader>
          <CardContent>
            {analytics?.error ? (
              <div className="text-danger-500">⚠️ {analytics.error}</div>
            ) : (
              <div className="space-y-1 text-sm">
                <div>Status: ✅ Healthy</div>
                {analytics?.active_files !== undefined && (<div>Active files: {analytics.active_files}</div>)}
                {analytics?.active_size_mb !== undefined && (<div>Active size: {analytics.active_size_mb?.toFixed(1)} MB</div>)}
                {analytics?.archive_size_mb !== undefined && (<div>Archive size: {analytics.archive_size_mb?.toFixed(1)} MB</div>)}
              </div>
            )}
          </CardContent>
        </Card>
      </section>
    </SidebarShell>
  )
}



