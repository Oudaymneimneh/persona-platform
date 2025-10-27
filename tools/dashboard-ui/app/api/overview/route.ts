import { NextResponse } from "next/server"
import { OverviewSchema } from "@/lib/types"
import { apiFetch, withRetry } from "@/lib/api"

export async function GET() {
    const data = await withRetry(() => apiFetch("/metrics/overview", { timeoutMs: 10000 }), 3)
    const parsed = OverviewSchema.safeParse(data)
    if (!parsed.success) {
        return NextResponse.json(
            { error: "Invalid schema", detail: parsed.error.format() },
            { status: 502 }
        )
    }
    return NextResponse.json(parsed.data)
}


