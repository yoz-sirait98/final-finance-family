# DESIGN.md: Family Finance

This file is the design direction for the frontend (`frontend/src`). Read it before any UI work. The antislop rules are applied on top of it as a filter.

Dial: ENERGY 2 / RHYTHM 2 / MOTION 1

> Reading this as: a household finance and life-management PWA for an Indonesian family (parents managing money, chores, meals and home assets together, often one-handed on a phone), in a warm "family ledger book" language, dial ENERGY 2 / RHYTHM 2 / MOTION 1.

## Identity

- **Personality:** steady, warm, trustworthy, plain-spoken. A well-kept household ledger, not a trading terminal and not a startup landing page.
- **Identity motif: the ledger double rule.** In bookkeeping a final total is underlined twice. The app uses the same gesture: the one figure that matters most on a screen (total balance, a page's grand total) sits on a marigold double rule (`.ledger-total`). It appears once per screen at most, so it keeps its meaning.
- **Second motif: ink on paper.** Content sits on warm paper; navigation is the dark ink "binding" on the left.

## Palette

Two core colours, one accent, plus functional status colours. Neutrals do not count.

| Role | Light | Dark | Why |
|---|---|---|---|
| Paper (page background) | `#F6F4EE` | `#15181C` | Warm off-white reads as paper and is softer than clinical blue-white for long sessions. |
| Surface (cards, inputs) | `#FFFFFF` | `#1D2126` | Plain surface; cards are defined by a border, not by blur or shadow. |
| Line (borders) | `#DEDACF` | `#343A41` | Warm hairline that belongs to the paper. |
| Ink (text) | `#1D2420` | `#ECEAE4` | Near-black with a warm cast; easier on the eye than pure black. |
| Ink muted | `#59615B` | `#A7ADB4` | Secondary text; passes 4.5:1 on paper and surface in both themes. |
| **Brand: ledger ink** | `#22405E` | `#8FB3D9` | Fountain-pen navy: serious, calm, money-appropriate. A solid colour, never a gradient. |
| **Accent: marigold** | `#D49A1F` | `#E9B44C` | Warm Indonesian marigold. Used only for the ledger double rule and the active nav icon. |
| Income | `#1E7A4C` | `#5CC08A` | Functional status colour. |
| Expense / danger | `#B23A2A` | `#F08A78` | Terracotta instead of alarm red: clear, but not panicky for everyday spending. |
| Warning (text) | `#8A5B00` | `#E9B44C` | Darkened marigold so warning text stays readable. |

Category colours chosen by users (task categories, pie-chart slices) are user data and are shown as they are.

## Typography

- **Body and figures: Inter** (already loaded in `index.html`). Why: tall x-height for small phone text, and tabular figures (`font-variant-numeric: tabular-nums`) keep rupiah columns aligned.
- **Display: Fraunces** (soft serif, page titles and headline amounts only). Why: gives the "ledger book" voice and separates "what this page is" from the dense data below it.
- No uppercase labels with wide tracking. Table headers and section labels are sentence case, semibold, muted.

## Shape, depth, motion

- Radius: 12px cards and modals, 8px buttons and inputs, 6px badges. Pills only for numeric counters and filter chips. Why: radius tells containers apart from controls.
- Depth: cards are flat with a 1px line. Shadows only for things that float above content (dropdowns, modals, toasts, the mobile FAB). Why: elevation means "this is on top".
- No glassmorphism. The paper background is opaque, so blur would add nothing.
- Motion (MOTION 1): colour and border transitions of 150ms on hover and focus. No hover lift, no fade-up on every card, no infinite pulses. Functional progress motion (OCR scan line, spinners) is kept and stops under `prefers-reduced-motion`.

## Layout

- RHYTHM 2: the app keeps a consistent shell (sidebar, top bar, page header), and each page's content is shaped by its data: lists stay lists, tables stay tables, cards only for things that are objects (an account, a goal, an asset).
- One focal point per screen: on the dashboard it is the total balance on the ledger double rule.
- Mobile first: 44px minimum tap targets, the desktop table and the mobile card list are both maintained (`d-none d-md-block` / `d-md-none`).

## Icons & Brand Mark

- **Brand mark (`favicon.svg`, `favicon.ico`, auth & sidebar mark):** Family Home Ledger (Option B, chosen by owner). Warm paper house silhouette (`#F6F4EE`) on a ledger-ink navy rounded tile (`#22405E`), carrying one navy ledger entry rule and the marigold double-rule total (`#D49A1F`). Browser & PWA `theme-color` is `#22405E` with `#F6F4EE` paper background.
- **UI icons:** Bootstrap Icons, chosen per meaning (wallet, cart, calendar). No sparkle, stars, magic or lightning glyphs as decoration; the AI advisor uses a chat glyph because it is a chat.

## Copy

- Plain, specific, bilingual (Indonesian and English through `locales/*.json`).
- No em dashes, no buzzwords, no generic "Get Started" CTAs. Buttons say what happens ("Save transaction", "Open scheduler").
