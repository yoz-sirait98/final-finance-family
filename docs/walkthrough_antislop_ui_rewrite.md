# Walkthrough: Antislop UI Rewrite (Family Ledger Book)

**Date:** 2026-12-15
**Branch:** `ui/antislop-rewrite`
**Goal:** Rewrite the `final-finance-family` frontend UI under the `antislop` design & engineering standards while keeping every backend config, Supabase schema, Pinia store, service layer, and Hermes integration untouched.

---

## 1. Design Direction & Design System (`DESIGN.md` + `frontend/src/style.css`)

- **Direction:** **Family Ledger Book** (`Dial: ENERGY 2 / RHYTHM 2 / MOTION 1`), using `Fraunces` for headings/page titles and `Inter` (`tabular-nums`) for aligned balances and tables.
- **Tokens & Themes:**
  - **Light mode:** Paper `#f6f4ee`, Surface `#ffffff`, Surface-2 `#efece4`, Ink `#1d2420`, Muted `#59615b`, Brand `#22405e`, Marigold accent `#d49a1f`.
  - **Dark mode:** Charcoal paper `#15181c`, Surface `#1d2126`, Surface-2 `#252a30`, Ink `#eceae4`, Muted `#a7adb4`, Brand `#8fb3d9`, Marigold accent `#e9b44c`.
- **Signatures & Guards:**
  - `.ledger-total` marigold double-underline (`border-bottom: 3px double var(--accent)`) applied exclusively to focal financial/household totals.
  - **Family Home Ledger Brand Mark (Option B):** Applied to [`favicon.svg`](file:///c:/Projects/final-finance-family/frontend/public/favicon.svg), 32x32 RGBA [`favicon.ico`](file:///c:/Projects/final-finance-family/frontend/public/favicon.ico), PWA manifest & browser `theme-color` (`#22405e` / `#f6f4ee`), `DashboardLayout.vue`, `LoginPage.vue`, and `RegisterPage.vue`.
  - Visible 2px `:focus-visible` rings in both light and dark modes (zero `outline: none`).
  - `cursor: pointer` on enabled controls, `cursor: not-allowed` on disabled controls, `min-height: 44px` interactive hit boxes on auth & mobile controls, and global `@media (prefers-reduced-motion: reduce)` override.

## 2. Vue Templates & Components Rewritten (51 `.vue` Files)

- **Root & Navigation:**
  - [`App.vue`](file:///c:/Projects/final-finance-family/frontend/src/App.vue): Global `Escape` listener closing open modals across `.vue-modal-backdrop`, `.modal-backdrop-custom`, `.modal.show.d-block`, and `.alarm-overlay`.
  - [`DashboardLayout.vue`](file:///c:/Projects/final-finance-family/frontend/src/layouts/DashboardLayout.vue): Skip-to-content link, semantic `<button>` controls, accessible ARIA roles/labels, and initial avatar badge.
- **Shared Components:** `AppToast.vue`, `GoalNotificationModal.vue`, `InstallPwa.vue`, `PushNotificationToggle.vue`, `SkeletonLoader.vue`.
- **Pages (20 route & hub views):** `LoginPage.vue`, `RegisterPage.vue`, `IconsGemPage.vue`, `DashboardPage.vue` (fixed pre-existing undefined `@change="loadAll"` handler, added error/chart loading states, `.ledger-total` hero balance), `AccountsPage.vue`, `BudgetsPage.vue`, `CategoriesPage.vue`, `GoalsPage.vue`, `MembersPage.vue`, `AiPage.vue`, `CalendarPage.vue`, `ProjectPocketsPage.vue`, `RecurringPage.vue`, `ReportsPage.vue`, `SettingsPage.vue` (added Light/Dark theme switch card), `ShoppingPage.vue`, `ShoppingDetailPage.vue`, `TransactionsPage.vue`, `AssetsPage.vue`, `SchedulerPage.vue`, and `MealsPage.vue` (fixed pre-existing `formatWeekRange` `toLocaleDateString` options bug).
- **Subcomponents:** 7 `components/assets/*`, 11 `components/scheduler/*` (`AgendaView`, `AlarmModal`, `CategoryManageModal`, `DayView`, `GoogleCalendarModal`, `MonthView`, `NotificationBanner`, `TaskCard`, `TaskDetailModal`, `TaskFormModal`, `WeekView`), and 5 `components/meals/*` (`AiRecipeModal`, `ExportShoppingModal`, `MealPlanModal`, `PantryItemModal`, `RecipeDetailModal`).

## 3. Copy, Accessibility & Repository Cleanup

- Removed all 20 em dashes, decorative emojis, and generic arrows from [`en.json`](file:///c:/Projects/final-finance-family/frontend/src/locales/en.json) and [`id.json`](file:///c:/Projects/final-finance-family/frontend/src/locales/id.json), plus 5 em-dash code comments in [`TransactionsPage.vue`](file:///c:/Projects/final-finance-family/frontend/src/pages/TransactionsPage.vue).
- Deleted 8 obsolete root patch scripts (`fix-brace.js`, `patch-locales.js`, `patch-vue.js`, `patch-wa-detail-robust.js`, `patch-wa-detail.js`, `patch-wa-robust.js`, `patch-wa-transactions.js`, `patch-wa.js`).
- Verified all 19 light/dark CSS token pairings and emphasis combinations pass WCAG 2.x AA via `antislop-human/contrast-check.py` (minimum passing ratio 5.00:1 on light warning badge; text on paper/surface 13.45:1 to 15.84:1; muted 5.81:1 to 7.87:1).

## 4. Build & Browser Click-Through Verification

- **Production Build:** `npx vite build` transformed 827 modules in 1.98s with 0 errors and generated PWA service worker `dist/sw.js` (85 precache entries).
- **Antislop Pattern Scan:** Verified 0 em dashes, 0 banned purple hexes, 0 `backdrop-filter`, 0 `outline: none`, 0 AI sparkle/magic/gem/robot/lightning icons, 0 `.text-gradient`, 0 marketing buzzwords, and valid JSON in both locale files.
- **Browser Click-Through (`http://127.0.0.1:4173`):**
  - Tested `/#/login` and `/#/register` across Desktop (`1440x900`), Tablet (`768x1024`), and Mobile (`375x812`) with 0px horizontal overflow.
  - Verified every interactive control meets `>= 44 x 44px` touch size across Desktop & Mobile.
  - Verified Light/Dark theme switching (`data-theme="dark"`), `EN`/`ID` locale toggling, keyboard `Tab`/`Shift+Tab` focus outlines across all 8 login controls, password visibility toggle, empty-submit validation, and protected-route unauthenticated redirects (`/transactions`, `/meals`, `/scheduler`, `/settings` -> `/login`) with 0 console errors and 0 failed requests.
