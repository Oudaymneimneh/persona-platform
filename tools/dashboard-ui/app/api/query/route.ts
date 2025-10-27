import { NextRequest, NextResponse } from "next/server"
import { ExecuteQueryReqSchema, ExecuteQueryResSchema } from "@/lib/types"
import { apiFetch, withRetry } from "@/lib/api"

export async function POST(req: NextRequest) {
    const body = await req.json().catch(() => ({}))
    const parsed = ExecuteQueryReqSchema.safeParse(body)
    if (!parsed.success) return NextResponse.json({ error: "Bad request" }, { status: 400 })

    const data = await withRetry(() => apiFetch("/query/execute", { method: "POST", body: parsed.data, timeoutMs: 60000 }), 2)
    const ok = ExecuteQueryResSchema.safeParse(data)
    if (!ok.success) return NextResponse.json({ error: "Invalid schema", detail: ok.error.format() }, { status: 502 })
    return NextResponse.json(ok.data)
}


