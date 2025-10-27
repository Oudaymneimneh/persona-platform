# Marcus AI UI Tokens (Single Source of Truth)

This document declares the design tokens and how to use them. Tailwind is configured to mirror these values exactly.

## Color Ramps (HSL)

- Primary (brand):
  - 100: `221 89% 96%`
  - 300: `221 90% 78%`
  - 500: `221 83% 53%`
  - 700: `221 75% 40%`
  - 900: `221 70% 23%`
- Neutral (gray):
  - 100: `210 15% 98%`
  - 300: `210 16% 93%`
  - 500: `217 12% 65%`
  - 700: `215 16% 27%`
  - 900: `215 25% 15%`
- Success:
  - 100: `142 45% 92%`
  - 300: `142 55% 75%`
  - 500: `142 72% 29%`
  - 700: `142 69% 20%`
  - 900: `142 70% 14%`
- Warning:
  - 100: `38 100% 95%`
  - 300: `38 95% 75%`
  - 500: `38 92% 50%`
  - 700: `38 90% 40%`
  - 900: `38 90% 25%`
- Danger:
  - 100: `0 85% 95%`
  - 300: `0 75% 75%`
  - 500: `0 72% 51%`
  - 700: `0 70% 40%`
  - 900: `0 65% 25%`

These are exposed as CSS variables in `app/globals.css`:

- `--color-primary-500` etc.
- `--color-neutral-500` etc.
- `--color-success-500` etc.
- `--color-warning-500` etc.
- `--color-danger-500` etc.

## Semantic Tokens

Light (`:root`):

- `--bg`: `0 0% 100%`
- `--fg`: `215 25% 12%`
- `--muted`: `var(--color-neutral-300)`
- `--card`: `0 0% 100%`
- `--card-foreground`: `215 25% 12%`
- `--border`: `214 17% 92%`
- `--ring`: `var(--color-primary-500)`
- `--primary`: `var(--color-primary-500)`
- `--primary-foreground`: `0 0% 100%`
- `--link`: `var(--color-primary-700)`

Dark (`.dark`):

- `--bg`: `222 47% 7%`
- `--fg`: `210 40% 96%`
- `--muted`: `217 32% 17%`
- `--card`: `222 47% 7%`
- `--card-foreground`: `210 40% 96%`
- `--border`: `217 19% 27%`
- `--ring`: `var(--color-primary-500)`
- `--primary`: `var(--color-primary-500)`
- `--primary-foreground`: `0 0% 100%`
- `--link`: `var(--color-primary-300)` (AA-compliant on dark bg)

## Type Scale

- `display`: 24px / 32px / 700
- `title`: 18px / 24px / 600
- `body`: 16px / 24px / 400
- `caption`: 14px / 20px / 400

## Spacing (8px grid)

- `--space-8`..`--space-64` mapped to 8,16,24,32,40,48,64px

## Radius

- `--radius-sm`: 6px
- `--radius-md`: 8px
- `--radius-lg`: 12px

## Shadows

- `--shadow-xs`: `0 1px 2px rgba(0,0,0,.06)`
- `--shadow-sm`: `0 1px 3px rgba(0,0,0,.1), 0 1px 2px rgba(0,0,0,.06)`
- `--shadow-md`: `0 4px 6px rgba(0,0,0,.1), 0 2px 4px rgba(0,0,0,.06)`
- `--shadow-lg`: `0 10px 15px rgba(0,0,0,.12), 0 4px 6px rgba(0,0,0,.08)`

## Tailwind Mapping

`tailwind.config.ts` maps these to theme:

- `colors.background = hsl(var(--bg))`, `colors.primary = hsl(var(--primary))`, and ramp access via `primary-500 = hsl(var(--color-primary-500))` etc.
- `fontSize`: display/title/body/caption
- `spacing`: uses `var(--space-*)`
- `borderRadius`: sm/md/lg from variables
- `boxShadow`: xs/sm/md/lg from variables

## Usage Examples

Button:

```tsx
<Button className="bg-primary text-primary-foreground hover:bg-[hsl(var(--color-primary-700))]" />
```

Card:

```tsx
<div className="bg-card text-card-foreground border border-border shadow-sm rounded-lg" />
```

Input:

```tsx
<input className="bg-background text-foreground border border-input focus:ring-[hsl(var(--ring))]" />
```

## Preview Grid (dev-only idea)

Use a small dev component to render boxes for `primary-100..900` and `neutral-100..900` to visually verify ramps.



