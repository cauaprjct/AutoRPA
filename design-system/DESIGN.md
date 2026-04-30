# DESIGN.md — AutoRPA Studio (Linear-inspired)

> **Use this file as the absolute reference for any UI work in this codebase.**  
> Inspired by Linear (`linear.app`). Ultra-minimal, precise, purple accent.

---

## 1. Visual Theme & Atmosphere

- **Mood:** quiet, technical, exact. Surfaces feel printed, not glossy.
- **Density:** information-rich but never crowded. Generous breathing room around primary actions.
- **Philosophy:**
  - Subtraction over decoration.
  - Border-driven hierarchy instead of heavy shadows.
  - Subtle glassmorphism on **floating headers and overlays only**, never on content cards.
  - Motion: 120–180ms `cubic-bezier(0.4, 0, 0.2, 1)`. Snappy, never bouncy.
- **Default mode:** **dark**. Light mode is supported but secondary.

---

## 2. Color Palette & Roles

### Brand
| Token | Hex | Role |
|---|---|---|
| `brand.primary` | `#5E6AD2` | Primary CTA, focused borders, active nav, links |
| `brand.primary-hover` | `#7C86E0` | Hover state of primary |
| `brand.primary-pressed` | `#4F58B8` | Pressed/active CTA |
| `brand.primary-soft` | `rgba(94,106,210,0.12)` | Selected nav background, subtle highlight |
| `brand.primary-glow` | `rgba(94,106,210,0.25)` | Focus ring outer halo |

### Dark mode (default)
| Token | Hex | Role |
|---|---|---|
| `bg.canvas` | `#08090A` | App background (outermost) |
| `bg.surface` | `#0F1011` | Panels, sidebar, cards |
| `bg.elevated` | `#191A1C` | Modals, popovers, hover surfaces |
| `bg.overlay` | `rgba(8,9,10,0.72)` | Dialog backdrop (with `backdrop-blur(8px)`) |
| `bg.input` | `#1C1D1F` | Input fields, search bars |
| `border.subtle` | `#1F2023` | Card borders, dividers |
| `border.default` | `#26282C` | Input borders, separators |
| `border.strong` | `#3A3D43` | Hover borders, focus on inputs |
| `text.primary` | `#F7F8F8` | Headings, body |
| `text.secondary` | `#B4B8BF` | Subtitles, descriptions |
| `text.tertiary` | `#8A8F98` | Captions, metadata, placeholders |
| `text.disabled` | `#62666D` | Disabled labels |

### Light mode
| Token | Hex | Role |
|---|---|---|
| `bg.canvas` | `#FFFFFF` | App background |
| `bg.surface` | `#FBFBFC` | Panels, cards |
| `bg.elevated` | `#FFFFFF` | Modals (with shadow) |
| `bg.input` | `#F4F5F8` | Inputs |
| `border.subtle` | `#EDEEF0` | Card borders |
| `border.default` | `#E1E4E8` | Inputs |
| `border.strong` | `#C7CACF` | Hover |
| `text.primary` | `#0F1011` | Headings |
| `text.secondary` | `#3C4149` | Body |
| `text.tertiary` | `#6B7280` | Captions |

### Semantic / Status
| Token | Hex | Role |
|---|---|---|
| `status.success` | `#4CB782` | Completed, online, success toast |
| `status.success-soft` | `rgba(76,183,130,0.12)` | Success badge bg |
| `status.warning` | `#F2C94C` | Pending, warnings |
| `status.warning-soft` | `rgba(242,201,76,0.14)` | Warning badge bg |
| `status.danger` | `#EB5757` | Failed, destructive |
| `status.danger-soft` | `rgba(235,87,87,0.12)` | Danger badge bg |
| `status.info` | `#5E6AD2` | Running, info |
| `status.info-soft` | `rgba(94,106,210,0.12)` | Info badge bg |

---

## 3. Typography

- **Sans:** `"Inter Variable", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`
- **Mono:** `"Berkeley Mono", "JetBrains Mono", ui-monospace, "SF Mono", Menlo, monospace`
- **Letter-spacing:** display sizes use `-0.02em` to `-0.03em` (tight). Body uses `-0.005em`.
- **Numbers:** always `font-feature-settings: "tnum", "ss01"` (tabular).

| Style | Size / line-height | Weight | Tracking | Use |
|---|---|---|---|---|
| `display-lg` | 40 / 44 | 600 | -0.03em | Hero / auth title |
| `display` | 32 / 36 | 600 | -0.025em | Page H1 |
| `h2` | 22 / 28 | 600 | -0.02em | Section title |
| `h3` | 17 / 24 | 600 | -0.015em | Card title |
| `body-lg` | 15 / 22 | 400 | -0.005em | Primary body |
| `body` | 14 / 20 | 400 | -0.005em | Default body, table cells |
| `body-sm` | 13 / 18 | 400 | 0 | Secondary body |
| `label` | 12 / 16 | 500 | 0 | Form labels, badges, nav |
| `caption` | 11 / 14 | 500 | 0.02em (uppercase) | Eyebrows, metadata |
| `mono` | 12 / 18 | 500 | 0 | IDs, code, timestamps |

---

## 4. Component Stylings

### Buttons
- **Height:** `28px` (sm), `32px` (md, default), `36px` (lg).
- **Radius:** `6px`.
- **Padding:** `0 12px` (md), `0 10px` (sm), `0 16px` (lg).
- **Font:** `13px / 500`, `-0.005em`, no uppercase.
- **Transition:** `all 120ms cubic-bezier(0.4,0,0.2,1)`.

| Variant | Default | Hover | Active | Disabled |
|---|---|---|---|---|
| **Primary** | bg `brand.primary`, text `#FFFFFF`, no border | bg `brand.primary-hover` | bg `brand.primary-pressed` | opacity 0.5 |
| **Secondary** | bg `bg.elevated`, border `border.default`, text `text.primary` | bg `#222428`, border `border.strong` | bg `#1C1D1F` | opacity 0.5 |
| **Ghost** | transparent, text `text.secondary` | bg `rgba(255,255,255,0.04)`, text `text.primary` | bg `rgba(255,255,255,0.06)` | opacity 0.5 |
| **Destructive** | bg `status.danger`, text `#FFFFFF` | bg `#F26B6B` | bg `#D04949` | opacity 0.5 |

Focus ring (all variants): `box-shadow: 0 0 0 2px var(--bg-canvas), 0 0 0 4px var(--brand-primary-glow)`.

### Inputs / Textareas / Selects
- Height `32px` (default), `36px` (large).
- Radius `6px`.
- bg `bg.input`, border `1px solid border.default`, text `13px / 500`.
- Placeholder `text.tertiary`.
- Hover: border `border.strong`. Focus: border `brand.primary` + ring `0 0 0 3px brand.primary-glow`.
- Disabled: bg `#16171A`, text `text.disabled`.

### Cards
- bg `bg.surface`. Border `1px solid border.subtle`. Radius `8px`.
- Padding `20px` (default) or `24px` (feature card).
- **No shadow on dark mode** — borders carry the elevation. Light mode may use `shadow-sm`.
- Hover (interactive cards only): border becomes `border.default`, optional `transform: translateY(-1px)` over 150ms.

### Badges
- Height `20px`, radius `999px` (full pill) **or** `4px` (square chip — preferred for status).
- Padding `0 8px`, `11px / 500`, uppercase, tracking `0.04em`.
- Use `status.*-soft` bg + matching `status.*` text. Prefer **square chip** for status; **pill** for counters.

### Navigation (Sidebar items)
- Height `28px`, radius `6px`, padding `0 8px`, gap `8px` (icon + label).
- Idle: text `text.secondary`, icon `text.tertiary`.
- Hover: bg `rgba(255,255,255,0.04)`, text `text.primary`.
- Active: bg `brand.primary-soft`, text `brand.primary`, **left accent bar** `2px × 16px` `brand.primary` rounded `1px` placed at the row's left edge.
- Section labels: `caption` style, `text.tertiary`, padding `0 8px`, margin-top `16px`.

### Header / Topbar
- Height `48px`. Sticky. bg `rgba(15,16,17,0.7)` + `backdrop-filter: blur(12px) saturate(160%)`.
- Bottom border `1px solid border.subtle`.
- Padding `0 24px`.
- Search: width `360px`, ghost variant, `⌘K` hint chip on the right.

### Modals / Dialogs
- Backdrop: `bg.overlay` + `backdrop-blur(8px)`.
- Dialog: `bg.elevated`, border `border.default`, radius `12px`, padding `24px`, max-width `480px`.
- Shadow (dark): `0 24px 48px -12px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.04)`.

### Toasts
- bg `bg.elevated`, border `border.default`, radius `8px`, padding `12px 16px`, gap `12px`.
- Status icon left, dismissible. Width `360px`. Slide-in from bottom-right, 200ms.

### Tables
- Row height `36px`. Header `caption` style, `text.tertiary`.
- Row borders only on **bottom**: `1px solid border.subtle`.
- Hover row: bg `rgba(255,255,255,0.025)`.
- Selected row: bg `brand.primary-soft`.

---

## 5. Layout Principles

### Spacing scale (4px base)
`0, 2, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128`

### Grid
- Sidebar: fixed `240px` (collapsed `56px`).
- Main column: max-width `1280px` for marketing, **fluid** for app.
- Page padding: `32px` desktop, `20px` tablet, `16px` mobile.
- Grid gutter: `16px` for tight grids, `24px` for cards.

### Whitespace
- Between sections: `48px`.
- Between cards in a grid: `16px`.
- Inside a card: `20px`.

---

## 6. Depth & Elevation

Dark mode uses **borders, not shadows**. Surfaces ascend by lightness:

```
bg.canvas  (#08090A)  →  bg.surface (#0F1011)  →  bg.elevated (#191A1C)  →  bg.input (#1C1D1F)
```

Reserved shadows:
- `shadow-pop` (dropdowns/popovers): `0 8px 24px -8px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.04)`
- `shadow-modal`: `0 24px 48px -12px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.04)`
- `shadow-focus`: `0 0 0 3px var(--brand-primary-glow)`

Light mode adds softer shadows:
- `shadow-sm`: `0 1px 2px rgba(15,16,17,0.04), 0 1px 3px rgba(15,16,17,0.06)`
- `shadow-md`: `0 4px 12px rgba(15,16,17,0.08)`

---

## 7. Do's and Don'ts

✅ **Do**
- Use 1px borders and lightness shifts to create depth in dark mode.
- Keep type tight (`-0.02em`) on display sizes.
- Use the purple accent **sparingly** — primary CTA, active state, focus ring, links. Nothing else.
- Animate at 120–180ms.
- Use tabular numerals for any number column.
- Round to multiples of 4px.

❌ **Don't**
- Don't use heavy box-shadows on dark cards.
- Don't introduce gradients except the auth/hero subtle radial purple glow.
- Don't use border-radius > 12px on UI controls (only avatars/full pills).
- Don't use uppercase except on `caption` and `badge` styles.
- Don't use more than one accent color per screen.
- Don't apply backdrop-blur to content cards — only floating headers/overlays.

---

## 8. Responsive Behavior

| Breakpoint | Width | Behavior |
|---|---|---|
| `sm` | ≥ 640px | 1-col stacks |
| `md` | ≥ 768px | Sidebar collapses to icon rail |
| `lg` | ≥ 1024px | Full sidebar `240px` |
| `xl` | ≥ 1280px | Wider grids (3–4 cards/row) |

- Touch targets: minimum `36×36px` on mobile.
- Sidebar on mobile becomes an off-canvas sheet from the left, backdrop-blurred.
- Header search collapses to icon button under `md`.

---

## 9. Agent Prompt Guide

When building any new UI:

1. Use **dark mode as default**. Apply CSS variables from `globals.css`.
2. Pick components from `frontend/components/ui/*` (shadcn) — do not reinvent.
3. Layout primitives:
   - Page wrapper: `<main className="px-8 py-8 max-w-screen-2xl mx-auto">`
   - Card: `<Card>` (border-subtle, bg-surface, p-5).
   - Section title: `text-h2 text-text-primary mb-4`.
4. Buttons default to **secondary**. Use **primary** only for the single most important action per view.
5. Status indicators always use **square chips** with semantic colors.
6. Numbers/IDs/timestamps in mono font.
7. Always include focus-visible ring (`brand.primary-glow`).
8. Animations: `transition: all 120ms cubic-bezier(0.4,0,0.2,1)`.

### Quick color reference (for prompts)
```
Brand: #5E6AD2 (primary), #7C86E0 (hover)
Dark canvas: #08090A | surface: #0F1011 | elevated: #191A1C
Borders: #1F2023 (subtle) | #26282C (default) | #3A3D43 (strong)
Text: #F7F8F8 | #B4B8BF | #8A8F98
Status: #4CB782 success | #F2C94C warn | #EB5757 danger
```
