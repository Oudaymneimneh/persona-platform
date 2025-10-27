/**
 * Design Tokens (Single Source of Truth)
 * - Colors: HSL ramps for primary, neutral, success, warning, danger (100/300/500/700/900)
 * - Semantics: bg/fg/muted/card/border/ring/primary/primary-foreground (light & dark)
 * - Type scale: display/title/body/caption
 * - Spacing: 8px grid tokens
 * - Radius: sm/md/lg
 * - Shadows: xs/sm/md/lg
 *
 * Usage examples:
 * - Button: bg = primary, text = primary-foreground
 * - Card: bg = card, text = card-foreground, border = border
 * - Input: bg = background, text = foreground, border = border, focus:ring = ring
 */

export const colorRamps = {
  primary: {
    100: "221 89% 96%",
    300: "221 90% 78%",
    500: "221 83% 53%",
    700: "221 75% 40%",
    900: "221 70% 23%",
  },
  neutral: {
    100: "210 15% 98%",
    300: "210 16% 93%",
    500: "217 12% 65%",
    700: "215 16% 27%",
    900: "215 25% 15%",
  },
  success: {
    100: "142 45% 92%",
    300: "142 55% 75%",
    500: "142 72% 29%",
    700: "142 69% 20%",
    900: "142 70% 14%",
  },
  warning: {
    100: "38 100% 95%",
    300: "38 95% 75%",
    500: "38 92% 50%",
    700: "38 90% 40%",
    900: "38 90% 25%",
  },
  danger: {
    100: "0 85% 95%",
    300: "0 75% 75%",
    500: "0 72% 51%",
    700: "0 70% 40%",
    900: "0 65% 25%",
  },
} as const;

export const semantics = {
  light: {
    bg: "0 0% 100%",
    fg: "215 25% 12%",
    muted: colorRamps.neutral[300],
    card: "0 0% 100%",
    cardForeground: "215 25% 12%",
    border: "214 17% 92%",
    ring: colorRamps.primary[500],
    primary: colorRamps.primary[500],
    primaryForeground: "0 0% 100%",
    popover: "0 0% 100%",
    popoverForeground: "215 25% 12%",
  },
  dark: {
    bg: "222 47% 7%",
    fg: "210 40% 96%",
    muted: "217 32% 17%",
    card: "222 47% 7%",
    cardForeground: "210 40% 96%",
    border: "217 19% 27%",
    ring: colorRamps.primary[500],
    primary: colorRamps.primary[500],
    primaryForeground: "0 0% 100%",
    popover: "222 47% 7%",
    popoverForeground: "210 40% 96%",
  },
} as const;

export const typeScale = {
  display: { size: "24px", lineHeight: "32px", weight: 700 },
  title: { size: "18px", lineHeight: "24px", weight: 600 },
  body: { size: "16px", lineHeight: "24px", weight: 400 },
  caption: { size: "14px", lineHeight: "20px", weight: 400 },
} as const;

export const spacing = {
  8: "8px",
  16: "16px",
  24: "24px",
  32: "32px",
  40: "40px",
  48: "48px",
  64: "64px",
} as const;

export const radius = {
  sm: "6px",
  md: "8px",
  lg: "12px",
} as const;

export const shadows = {
  xs: "0 1px 2px rgba(0,0,0,.06)",
  sm: "0 1px 3px rgba(0,0,0,.1), 0 1px 2px rgba(0,0,0,.06)",
  md: "0 4px 6px rgba(0,0,0,.1), 0 2px 4px rgba(0,0,0,.06)",
  lg: "0 10px 15px rgba(0,0,0,.12), 0 4px 6px rgba(0,0,0,.08)",
} as const;

export const tokens = {
  colorRamps,
  semantics,
  typeScale,
  spacing,
  radius,
  shadows,
};

export default tokens;



