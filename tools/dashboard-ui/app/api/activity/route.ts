import { NextResponse } from "next/server"
import { withRetry, apiFetch } from "@/lib/api"
import { RecentActivitySchema } from "@/lib/types"

export async function GET() {
  const data = await withRetry(() => apiFetch("/events/recent?limit=50", { timeoutMs: 10000 }), 3)
  const parsed = RecentActivitySchema.safeParse(data)
  if (!parsed.success)
    return NextResponse.json({ error: "Invalid schema", detail: parsed.error.format() }, { status: 502 })
  return NextResponse.json(parsed.data)
}



