# HARSH.DEV — Design System (`V1.0.0`)

## 1. Color Tokens

### Dark Theme (Graphite Terminal + Cyan Accents)
| Token | Hex | Usage |
| :--- | :--- | :--- |
| `bg.primary` | `#090D12` | Canvas & outer frame |
| `bg.secondary` | `#0F1720` | Terminal titlebar & nested panels |
| `bg.card` | `#111A24` | Project & metric cards |
| `border.default` | `#25313C` | 1px card & panel borders |
| `text.primary` | `#F1F5F9` | Headings, primary values |
| `text.secondary` | `#94A3B8` | Labels, metadata, descriptions |
| `accent.emerald` | `#49E9A0` | Prompt, `[ OK ]`, active indicators |
| `accent.cyan` | `#38BDF8` | Secondary highlights, links, focus tags |

### Light Theme
| Token | Hex | Usage |
| :--- | :--- | :--- |
| `bg.primary` | `#FFFFFF` | Canvas & outer frame |
| `bg.secondary` | `#F6F8FA` | Terminal titlebar & nested panels |
| `bg.card` | `#F1F5F9` | Project & metric cards |
| `border.default` | `#D0D7DE` | 1px card & panel borders |
| `text.primary` | `#17212B` | Headings, primary values |
| `text.secondary` | `#57606A` | Labels, metadata, descriptions |
| `accent.emerald` | `#087F5B` | Prompt, `[ OK ]`, active indicators |
| `accent.cyan` | `#0369A1` | Secondary highlights, links, focus tags |

## 2. Typography
- **Font Stack:** `ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace`
- **Scale:**
  - Hero Name: `28px`–`32px`, `font-weight: 700`, letter-spacing `1.5px`
  - Role / Subtitle: `14px`–`15px`, `font-weight: 600`
  - Section / Terminal Command: `13px`, `font-weight: 600`
  - Body / Key-Value: `12px`–`13px`, line-height `1.55`
  - Micro / Metadata: `10.5px`–`11px`

## 3. Layout & Geometry
- **Canvas Width:** `900px` (`viewBox="0 0 900 H"`)
- **Outer Padding:** `24px`–`28px`
- **Corner Radius:** `12px` (outer window), `8px` (inner cards), `4px` (pills/tags)
- **Accessibility:** Essential text also lives in `README.md` Markdown; all SVGs include `<title>` and `<desc>`.

## 4. Animation System
- **Engine:** Native SVG CSS `@keyframes` + SMIL `<animate>` (zero JavaScript).
- **Duration:** `2.0s`–`3.5s` play-once (`fill-mode: forwards`) so content freezes cleanly.
- **Reduced Motion:** `@media (prefers-reduced-motion: reduce)` immediately shows final state (`opacity: 1; animation: none`).

## 5. Three Design Concepts
1. **Concept A — Graphite Terminal (Recommended):** Classic macOS/Linux terminal window chrome, crisp `[ OK ]` boot sequence on the left, structured system-status card on the right, balanced emerald + cyan accents.
2. **Concept B — Cyber Split HUD:** Sharp architectural grid with a subtle cyan/emerald top accent bar, dual-column telemetry header, and high-contrast status pills.
3. **Concept C — Minimal Editorial Mono:** Ultra-clean, border-light typographic layout with a single-line prompt, generous whitespace, and understated emerald cursor.
