---
name: "hariri-dev-paper-and-ink-hybrid"
version: "2.0"
tokens:
  colors:
    background: "#FAF9F6"
    surface: "#FFFFFF"
    surface_subtle: "#F3F1EC"
    foreground: "#0F172A"
    muted: "#475569"
    primary: "#065F46"
    primary_hover: "#064E3B"
    border: "#E6E2DA"
  typography:
    font-sans: "'Manrope', 'IBM Plex Sans Arabic', system-ui, sans-serif"
    font-ar: "'IBM Plex Sans Arabic', 'Manrope', system-ui, sans-serif"
    font-mono: "'JetBrains Mono', ui-monospace, monospace"
---

# 1. Visual Theme & Atmosphere
Refined Paper & Ink (Hybrid) — a calm, light-only bilingual (EN + AR RTL) engineering portfolio with warm editorial parchment surfaces, crisp hairline grids, and zero decorative AI-slop. Built with zero-build vanilla CSS and Jinja2 server-rendered HTML so pages ship fast with no Node build pipeline in Docker.

# 2. Color Palette & Roles
| Role | Token | Value | Notes |
| --- | --- | --- | --- |
| Canvas background | `--bg` | `#FAF9F6` | Warm parchment primary canvas (alternates with `--surface`) |
| Elevated surface | `--surface` | `#FFFFFF` | Cards, project band, skills band, mobile drawer |
| Subtle surface tint | `--surface-subtle` | `#F3F1EC` | Snapshot header, project metadata bar, inline `code` background |
| Primary ink | `--ink` | `#0F172A` | Headings, body copy, wordmark (WCAG AAA on `#FAF9F6`/`#FFFFFF`) |
| Muted ink | `--muted` | `#475569` | Secondary copy, dates, metadata (WCAG AA >= 6.9:1 on `#FAF9F6`) |
| Primary accent / CTA | `--accent` | `#065F46` | Deep forest emerald harmonized to the `hariri-dev` SVG logo |
| Accent hover | `--accent-hover` | `#064E3B` | Hover/active state matching logo gradient origin |
| Accent soft tint | `--accent-soft` | `#ECFDF5` | Featured tags, mobile language button |
| Accent border | `--accent-border` | `#A7F3D0` | Paired hairline for `--accent-soft` |
| Hairline divider | `--hairline` | `#E6E2DA` | Warm stone structural borders and section separators |
| Control border | `--hairline-strong` | `#CBD5E1` | Inputs and mobile toggle buttons |
| Error ink / bg | `--danger` / `--danger-bg` | `#B42318` / `#FEF2F2` | Form validation alerts |

# 3. Typography Rules
- **English / UI**: `Manrope` (400, 600, 700, 800), tight negative display tracking (`-0.025em`) scoped strictly to `[dir="ltr"]`.
- **Arabic RTL**: `IBM Plex Sans Arabic` (400, 600, 700) via `[dir="rtl"] body`; `letter-spacing: 0` enforced on all RTL headings and `.mono` labels so Arabic letterforms stay connected.
- **Monospace**: `JetBrains Mono` sparingly for dates, metadata keys, category labels, and inline `<code>` tags (`unicode-bidi: isolate; direction: ltr`).
- **Scale & Measure**: Body `1rem`, unitless `line-height: 1.65` (headings `1.1–1.2`), prose measure capped at `58–65ch`, `font-variant-numeric: tabular-nums` on dates and numeric specs.

# 4. Component Stylings
- **Brand Logo**: Verbatim horizontal `hariri-dev` inline SVG logo in the header; never replaced with initials or substitute marks.
- **Header & Desktop Nav**: Sticky opaque `--bg` bar (`min-height: 4.5rem`), 4 core anchor links (`Projects`, `Experience`, `Skills`, `Contact`) + optional `Testimonials` + hairline-separated EN/AR language toggle.
- **Mobile Navigation Drawer**: Native top-layer `<dialog class="nav-drawer" id="nav-drawer" closedby="any">` opened with `showModal()`. Opaque `#FFFFFF` surface, `rgba(15, 23, 42, 0.48)` backdrop scrim, explicit `48x48px` close button with `autofocus`, `>= 52px` nav link hit targets, `overscroll-behavior: contain` scroll containment (no `html`/`body` overflow lock), and pointer-position fallback for browsers lacking `closedby`.
- **Buttons**: Minimum `44px` height, `8px` radius. Primary: solid `#065F46` fill with `#FFFFFF` text. Secondary: `#FFFFFF` fill with `1px solid #0F172A`.
- **Project Cards**: Balanced 2-column grid with stretched-link full-card clickability, optional 16:9 lazy thumbnail or warm metadata bar, compact tech tags, and directional arrow CTA.
- **Experience Rows**: Bordered tabular layout (`14rem` date/location column + content column) separated by `1px solid #E6E2DA` hairlines.
- **Skills Matrix**: Single-axis hairline `<dl>` rows so every category renders cleanly without orphan grid columns or noisy pill walls.
- **Forms**: Explicit labels, `>= 44px` inputs, `autocomplete`/`inputmode`/`spellcheck`, inline validation errors with `aria-invalid` + `aria-describedby`, double-submit lock with `aria-busy`, and visible `focus-visible` outlines.

# 5. Layout Principles
- Container max-width `70rem` with fluid inline padding `clamp(1.25rem, 4vw, 2.5rem)`.
- Proof-first homepage sequence: **Hero (with Engineering Snapshot) -> Featured Projects -> Experience -> Skills -> Education & Certificates -> Contact -> Footer**.
- Alternating `--bg` (`#FAF9F6`) and `--surface` (`#FFFFFF`) full-bleed bands establish rhythm without nested card-inside-card clutter.
- `scroll-margin-top` offsets all section/anchor IDs cleanly below the sticky header.

# 6. Depth & Elevation
- Flat hairline-first depth (`1px solid #E6E2DA`), subtle `--shadow-sm` (`0 1px 2px rgba(15, 23, 42, 0.05)`) only on elevated containers (snapshot, experience table, credential cards).
- Top-layer `<dialog>` eliminates stacking-context bugs completely — hero elements can never paint over or intercept taps on the open mobile drawer.

# 7. Do's and Don'ts
- **Do**: Keep `<code>` rendering via the XSS-safe `inline_code` Jinja filter instead of showing raw Markdown backticks.
- **Do**: Use CSS logical properties (`margin-inline`, `padding-inline`, `inset-inline-*`, `border-inline-*`) for native LTR/RTL mirroring.
- **Do**: List explicit transition properties (`color`, `background-color`, `border-color`, `transform`, `opacity`) and honor `prefers-reduced-motion: reduce`.
- **Don't**: Render a dark monogram `"M"` placeholder box when no profile avatar URL is set.
- **Don't**: Add macOS traffic-light dots, pulsing status dots, purple/neon glow gradients, `"Hello, I'm"` hero clichés, or `transition: all`.
- **Don't**: Add `role="dialog"`, `aria-modal`, manual focus traps, or `html { overflow: hidden }` on native `showModal()` dialogs.

# 8. Responsive Behavior
- **Desktop (`> 900px`)**: Asymmetric 2-column Hero (`1.3fr / 0.95fr`), 2-column Projects, tabular Experience/Skills rows, paired Education & Certificates, 2-column Contact.
- **Tablet (`<= 900px` / `<= 820px`)**: Hero stacks to 1 column; header switches cleanly to mobile language button + menu trigger opening the top-layer `<dialog>` drawer.
- **Mobile (`<= 760px` / `375px`)**: Projects, Experience, Skills, Credentials, and Contact stack cleanly to 1 column; form name/email row stacks under `600px`; zero horizontal overflow.

# 9. Agent Prompt Guide
When extending public pages, reuse `:root` tokens and existing classes in `app/static/css/main.css`, keep `translations/en.json` and `translations/ar.json` in exact key parity, keep changes zero-build (no Tailwind/Node toolchain), and verify EN + AR RTL at both `1440x900` and `375x812` viewports.
