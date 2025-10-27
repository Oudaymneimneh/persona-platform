import { describe, it, expect, vi, beforeEach } from "vitest"
import { MetricsSeriesSchema, HealthSchema } from "@/lib/types"

describe("route handlers", () => {
  beforeEach(() => vi.restoreAllMocks())

  it("metrics schema happy path", () => {
    const payload = { window: "24h", bucket: "5m", points: [{ t: Date.now(), p50: 1, p95: 2, p99: 3 }] }
    expect(MetricsSeriesSchema.safeParse(payload).success).toBe(true)
  })

  it("metrics schema invalid -> 502 expectation", () => {
    const payload = { window: "24h", bucket: "5m", points: [] }
    expect(MetricsSeriesSchema.safeParse(payload).success).toBe(false)
  })

  it("health schema happy path", () => {
    const payload = { db: { reachable: true }, analytics: {}, backups: {}, runtime: {} }
    expect(HealthSchema.safeParse(payload).success).toBe(true)
  })
})


