Unitech Texmech is a precision manufacturing / engineering components supplier. The app is an internal operations tool — not a consumer product. The aesthetic should feel like a well-designed ERP: confident, structured, and precise. A warm-light theme fits the business context: manufacturing is a tangible, physical industry that doesn't belong in a dark hacker aesthetic. The UI should feel like high-quality ledger paper — crisp, authoritative, and legible.

---

```
DESIGN_BRIEF_START

THEME:       warm-light
PERSONALITY: precise trustworthy

FONTS:
  Heading:   Syne, weight 600
  Body:      Source Sans 3, weight 400/500
  Accent:    JetBrains Mono (document numbers, GSTIN, currency values)

COLORS (CSS variables — all hex values):
  --color-bg:         #F7F5F0   ← warm off-white page background
  --color-surface:    #FFFFFF   ← cards, form panels, document body
  --color-border:     #DDD9D0   ← dividers, outlines
  --color-text:       #1C1A18   ← primary text
  --color-text-muted: #6B6760   ← labels, field names, column headers
  --color-primary:    #1A4D6E   ← dominant brand — deep industrial blue
  --color-accent:     #C4622D   ← CTAs, active states, print button — burnt sienna
  --color-success:    #2D6A4F
  --color-warning:    #B5620A
  --color-danger:     #A52020

BACKGROUND:  Warm off-white flat fill (#F7F5F0) with a subtle 1px grid of warm
             beige lines at 24px intervals, evoking ledger paper; no gradients.

MOTION:      Page load: form fields fade in with 40ms stagger (opacity 0→1,
             translateY 4px→0); micro-interactions: tax calculation fields update
             with a 120ms ease-out number transition; print button pulses once on
             document save confirmation.

LAYOUT:      High density, structured; document creation uses a two-column layout
             (customer/meta left, line items right); tables for all list views with
             fixed column widths; cards only for summary metric blocks on the
             dashboard.

AVOID:
  (1) Rounded pill buttons that feel consumer-app soft — use rectangular buttons
      with 4px radius only.
  (2) Coloured backgrounds on data rows — use thin borders only; coloured rows
      obscure financial data.
  (3) Any sidebar navigation with icons-only mode — this is a desktop tool used
      by non-technical staff, always show labels.

REFERENCE:   Tally ERP's clarity meets a well-typeset Indian ledger book —
             structured, authoritative, warm paper tones, no decoration for its
             own sake.

DESIGN_BRIEF_END
```
