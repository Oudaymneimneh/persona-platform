/* Contrast validation for WCAG AA (>= 4.5:1) */
type RGB = { r: number; g: number; b: number }

function hslToRgb(h: number, s: number, l: number): RGB {
  s /= 100
  l /= 100
  const k = (n: number) => (n + h / 30) % 12
  const a = s * Math.min(l, 1 - l)
  const f = (n: number) => l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)))
  return { r: Math.round(255 * f(0)), g: Math.round(255 * f(8)), b: Math.round(255 * f(4)) }
}

function relativeLuminance({ r, g, b }: RGB): number {
  const toLin = (v: number) => {
    const s = v / 255
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4)
  }
  const R = toLin(r)
  const G = toLin(g)
  const B = toLin(b)
  return 0.2126 * R + 0.7152 * G + 0.0722 * B
}

function contrastRatio(fg: RGB, bg: RGB): number {
  const L1 = relativeLuminance(fg)
  const L2 = relativeLuminance(bg)
  const lighter = Math.max(L1, L2)
  const darker = Math.min(L1, L2)
  return (lighter + 0.05) / (darker + 0.05)
}

function parseHsl(hsl: string): [number, number, number] {
  // Supports "h s% l%"
  const [h, s, l] = hsl.split(" ").map((v, i) => (i === 0 ? Number(v) : Number(v.replace("%", ""))))
  return [h, s, l]
}

function assertAA(name: string, fgHsl: string, bgHsl: string) {
  const [fh, fs, fl] = parseHsl(fgHsl)
  const [bh, bs, bl] = parseHsl(bgHsl)
  const fg = hslToRgb(fh, fs, fl)
  const bg = hslToRgb(bh, bs, bl)
  const ratio = contrastRatio(fg, bg)
  const pass = ratio >= 4.5
  if (!pass) {
    throw new Error(`${name} contrast ${ratio.toFixed(2)} failed (< 4.5) for fg ${fgHsl} on bg ${bgHsl}`)
  } else {
    console.log(`PASS ${name}: ${ratio.toFixed(2)}`)
  }
}

// Define the pairs (light & dark) – must match globals.css semantics
const pairs = [
  // Light
  ["light: body", process.env.FG_LIGHT!, process.env.BG_LIGHT!],
  ["light: primary-button", process.env.PRIMARY_LIGHT!, process.env.PRIMARY_FG_LIGHT!],
  ["light: link", process.env.PRIMARY_LIGHT!, process.env.BG_LIGHT!],
  ["light: card", process.env.CARD_FG_LIGHT!, process.env.CARD_LIGHT!],
  // Dark
  ["dark: body", process.env.FG_DARK!, process.env.BG_DARK!],
  ["dark: primary-button", process.env.PRIMARY_DARK!, process.env.PRIMARY_FG_DARK!],
  ["dark: link", process.env.PRIMARY_DARK!, process.env.BG_DARK!],
  ["dark: card", process.env.CARD_FG_DARK!, process.env.CARD_DARK!],
] as const

function main() {
  for (const [name, fg, bg] of pairs) {
    assertAA(name, fg as string, bg as string)
  }
}

main()



