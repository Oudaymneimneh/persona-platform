export function formatTs(ts?: number) {
  if (!ts) return "—"
  try { return new Date(ts).toLocaleString() } catch { return "—" }
}

export function formatPct(v?: number, digits = 0) {
  if (v == null || Number.isNaN(v)) return "—"
  return `${(v * 100).toFixed(digits)}%`
}

export function formatMs(v?: number) {
  if (v == null || Number.isNaN(v)) return "—"
  return `${Math.round(v)} ms`
}

export function fromNowMs(msAgo?: number) {
  if (msAgo == null) return "—"
  const sec = Math.floor(msAgo / 1000)
  if (sec < 60) return `${sec}s ago`
  const min = Math.floor(sec / 60)
  if (min < 60) return `${min}m ago`
  const hr = Math.floor(min / 60)
  if (hr < 24) return `${hr}h ago`
  const d = Math.floor(hr / 24)
  return `${d}d ago`
}


