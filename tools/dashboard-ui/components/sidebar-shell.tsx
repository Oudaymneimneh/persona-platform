"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet";
import { Separator } from "@/components/ui/separator";
import { Menu, Home, Search, BarChart3, Settings, Database, Activity, ScrollText } from "lucide-react";

const nav = [
  { href: "/overview", label: "Overview", icon: Home },
  { href: "/query-testing", label: "Query Testing", icon: Search },
  { href: "/metrics", label: "Metrics & Analytics", icon: BarChart3 },
  { href: "/system-health", label: "System Health", icon: Activity },
  { href: "/data", label: "Data Management", icon: Database },
  { href: "/events", label: "Event Explorer", icon: ScrollText },
  { href: "/settings", label: "Settings", icon: Settings },
];

function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="hidden w-64 shrink-0 border-r bg-sidebar p-4 text-sm text-sidebar-foreground md:block" aria-label="Primary">
      <div className="mb-3 text-xs font-medium text-muted-foreground">Marcus AI</div>
      <nav className="grid gap-1" role="navigation">
        {nav.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-2 rounded-md px-3 py-2 transition-colors",
                active
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
              )}
              aria-current={active ? "page" : undefined}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}

export function SidebarShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh">
      <Sidebar />
      <div className="flex w-full flex-col">
        <header className="flex h-14 items-center gap-2 border-b px-3" role="banner">
          <div className="md:hidden">
            <Sheet>
              <SheetTrigger asChild>
                <Button size="icon" variant="ghost" aria-label="Open navigation">
                  <Menu className="h-5 w-5" />
                </Button>
              </SheetTrigger>
              <SheetContent side="left" className="w-72 p-0">
                <div className="p-4">
                  <div className="mb-3 text-xs font-medium text-muted-foreground">Marcus AI</div>
                  <Separator className="mb-3" />
                  <nav className="grid gap-1" aria-label="Drawer navigation">
                    {nav.map((item) => {
                      const Icon = item.icon;
                      return (
                        <Link
                          key={item.href}
                          href={item.href}
                          className="flex items-center gap-2 rounded-md px-3 py-2 hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
                        >
                          <Icon className="h-4 w-4" />
                          {item.label}
                        </Link>
                      );
                    })}
                  </nav>
                </div>
              </SheetContent>
            </Sheet>
          </div>
          <a href="#main" className="sr-only focus:not-sr-only focus-visible:outline-[3px] focus-visible:outline-ring focus-visible:outline">
            Skip to main content
          </a>
          <div className="text-sm font-medium">Internal RAG Dashboard</div>
          <div className="ml-auto" />
        </header>
        <main id="main" className="flex-1" role="main">{children}</main>
      </div>
    </div>
  );
}


