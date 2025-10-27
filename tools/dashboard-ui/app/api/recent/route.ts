import { NextRequest, NextResponse } from "next/server"
import { RecentActivitySchema } from "@/lib/types"
import { apiFetch, withRetry } from "@/lib/api"

export async function GET(req: NextRequest) {
	try {
		const { searchParams } = new URL(req.url)
		const limit = Number(searchParams.get("limit") ?? 50)
    const json = await withRetry(() => apiFetch(`/events/recent?limit=${limit}`, { timeoutMs: 10000 }), 3)
		const data = RecentActivitySchema.parse(json)
		return NextResponse.json(data)
	} catch (e) {
		const msg = e instanceof Error ? e.message : "recent_failed"
		return NextResponse.json({ error: msg }, { status: 502 })
	}
}


