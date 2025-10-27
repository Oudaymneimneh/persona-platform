import { describe, it, expect } from "vitest"
import { formatTs, formatPct, formatMs, fromNowMs } from "@/lib/format"

describe("format utils", () => {
  it("formats ts", () => {
    const out = formatTs(1730000000000)
    expect(typeof out).toBe("string")
  })
  it("formats pct", () => {
    expect(formatPct(0.123, 1)).toBe("12.3%")
    expect(formatPct()).toBe("—")
  })
  it("formats ms", () => {
    expect(formatMs(12.7)).toBe("13 ms")
  })
  it("fromNowMs", () => {
    expect(fromNowMs(30_000)).toContain("s")
    expect(fromNowMs(3_600_000)).toContain("h")
  })
})


