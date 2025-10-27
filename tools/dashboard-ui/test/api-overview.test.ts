import { describe, it, expect, vi, beforeEach } from "vitest"
import { OverviewSchema } from "@/lib/types"

describe("Overview schema", () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it("accepts valid payload", () => {
    const payload = {
      totals: { events: 1, queries: 2, errors: 0 },
      latency: { p50: 10, p95: 20, p99: 30 },
      successRate: 0.9,
    }
    const parsed = OverviewSchema.safeParse(payload)
    expect(parsed.success).toBe(true)
  })

  it("rejects invalid payload", () => {
    const payload = {
      totals: { events: -1, queries: 2, errors: 0 },
      latency: { p50: 10, p95: 20, p99: 30 },
      successRate: 1.2,
    }
    const parsed = OverviewSchema.safeParse(payload)
    expect(parsed.success).toBe(false)
  })
})



