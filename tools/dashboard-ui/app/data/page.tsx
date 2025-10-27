import { SidebarShell } from "@/components/sidebar-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export default function DataManagementPage() {
  return (
    <SidebarShell>
      <section className="grid gap-4 p-6" aria-labelledby="data-heading">
        <h1 id="data-heading" className="text-display font-semibold">Data Management</h1>
        <Card>
          <CardHeader><CardTitle>Export Events</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            <div className="grid gap-2 md:grid-cols-2">
              <div>
                <Label htmlFor="days">Days of history</Label>
                <Input id="days" type="number" min={1} defaultValue={30} />
              </div>
              <div>
                <Label htmlFor="path">Output path</Label>
                <Input id="path" placeholder="exports/events_YYYYMMDD.json" />
              </div>
            </div>
            <Button aria-label="Export events">Export</Button>
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Import Events</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            <div className="grid gap-2 md:grid-cols-2">
              <div>
                <Label htmlFor="import">Import path</Label>
                <Input id="import" placeholder="exports/events.json" />
              </div>
            </div>
            <Button aria-label="Import events">Import</Button>
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Create Backup</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            <div>
              <Label htmlFor="backup">Backup path</Label>
              <Input id="backup" placeholder="backups/events_YYYYMMDD_HHMMSS.db" />
            </div>
            <Button aria-label="Create backup">Create Backup</Button>
          </CardContent>
        </Card>
      </section>
    </SidebarShell>
  )
}



