import { describe, it, expect } from "vitest"
import { MetricsSeriesSchema, HealthSchema } from "@/lib/types"

describe("MetricsSeries schema", () => {
  it("accepts valid series", () => {
    const payload = {
      window: "24h",
      bucket: "5m",
      points: [
        { t: Date.now(), p50: 10, p95: 20, p99: 30, usageByModel: { gpt4: 5 } },
      ],
    }
    const parsed = MetricsSeriesSchema.safeParse(payload)
    expect(parsed.success).toBe(true)
  })

  it("rejects empty points", () => {
    const payload = { window: "24h", bucket: "5m", points: [] }
    const parsed = MetricsSeriesSchema.safeParse(payload)
    expect(parsed.success).toBe(false)
  })
})

describe("Health schema", () => {
  it("accepts minimal valid", () => {
    const payload = {
      db: { reachable: true },
      analytics: {},
      backups: {},
      runtime: {},
    }
    const parsed = HealthSchema.safeParse(payload)
    expect(parsed.success).toBe(true)
  })

  it("rejects invalid ranges", () => {
    const payload = {
      db: { reachable: true },
      analytics: {},
      backups: {},
      runtime: { errorRate1h: 2, diskUsagePct: 120 },
    }
    const parsed = HealthSchema.safeParse(payload)
    expect(parsed.success).toBe(false)
  })
})


