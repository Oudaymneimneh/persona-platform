import { SidebarShell } from "@/components/sidebar-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

async function getRecent() {
  const res = await fetch("/api/activity?limit=50", { cache: "no-store" })
  if (!res.ok) return { items: [] as Array<{ id:string; ts:number; kind:string; actor?:string }> }
  return res.json()
}

export default async function EventExplorerPage() {
  const data = await getRecent()
  return (
    <SidebarShell>
      <section className="p-6" aria-labelledby="events-heading">
        <h1 id="events-heading" className="text-display font-semibold">Event Explorer</h1>
        <Card className="mt-4">
          <CardHeader><CardTitle>Recent Events</CardTitle></CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table role="table" className="w-full text-sm">
                <thead>
                  <tr>
                    <th scope="col" className="px-4 py-2 text-left">Time</th>
                    <th scope="col" className="px-4 py-2 text-left">Kind</th>
                    <th scope="col" className="px-4 py-2 text-left">Actor</th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.length ? data.items.map((it: { id:string; ts:number; kind:string; actor?:string }) => (
                    <tr key={it.id} className="border-t border-border">
                      <th scope="row" className="px-4 py-2">{new Date(it.ts).toLocaleString()}</th>
                      <td className="px-4 py-2">{it.kind}</td>
                      <td className="px-4 py-2">{it.actor ?? "—"}</td>
                    </tr>
                  )) : (
                    <tr><td colSpan={3} className="px-4 py-4 text-muted-foreground">No recent events</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </section>
    </SidebarShell>
  )
}


