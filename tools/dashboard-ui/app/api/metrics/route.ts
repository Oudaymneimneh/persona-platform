import { NextResponse } from "next/server"
import { MetricsSeriesSchema } from "@/lib/types"
import { apiFetch, withRetry } from "@/lib/api"

export async function GET(req: Request) {
    const url = new URL(req.url)
    const windowParam = url.searchParams.get("window") ?? "24h"
    const bucketParam = url.searchParams.get("bucket") ?? "5m"

    try {
        const data = await withRetry(
            () => apiFetch(`/metrics?window=${encodeURIComponent(windowParam)}&bucket=${encodeURIComponent(bucketParam)}`, { timeoutMs: 12000 }),
            3
        )
        const parsed = MetricsSeriesSchema.safeParse(data)
        if (!parsed.success) {
            return NextResponse.json(
                { error: "Invalid schema", detail: parsed.error.format() },
                { status: 502 }
            )
        }
        return NextResponse.json(parsed.data, { headers: { "Cache-Control": "s-maxage=30, stale-while-revalidate=60" } })
    } catch (e) {
        const status = typeof (e as { status?: number })?.status === "number" ? (e as { status?: number }).status! : 502
        return NextResponse.json(
            { error: "Upstream error", message: e instanceof Error ? e.message : "Unknown error" },
            { status }
        )
    }
}


