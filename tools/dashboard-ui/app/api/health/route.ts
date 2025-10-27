import { NextResponse } from "next/server"
import { HealthSchema } from "@/lib/types"
import { apiFetch, withRetry } from "@/lib/api"

export async function GET() {
    try {
        const data = await withRetry(() => apiFetch("/health", { timeoutMs: 10_000 }), 3)
        const parsed = HealthSchema.safeParse(data)
        if (!parsed.success) {
            return NextResponse.json(
                { error: "Invalid schema", detail: parsed.error.format() },
                { status: 502 }
            )
        }
        return NextResponse.json(parsed.data, { headers: { "Cache-Control": "no-store" } })
    } catch (e) {
        const status = typeof (e as { status?: number })?.status === "number" ? (e as { status?: number }).status! : 502
        const message = e instanceof Error ? e.message : "Unknown error"
        return NextResponse.json(
            { error: "Upstream error", message },
            { status }
        )
    }
}


