# Tasks Checklist: Antislop UI Rewrite (December 2026)

- [x] **1. Design Direction & Design System**
  - [x] Create `DESIGN.md` defining Family Ledger Book palette, typography, dials (`ENERGY 2 / RHYTHM 2 / MOTION 1`), and decision log
  - [x] Rewrite `frontend/src/style.css` tokens, light/dark Bootstrap bridge, `.ledger-total`, focus rings, and 44px touch targets
  - [x] Verify WCAG AA contrast ratios via `antislop-human/contrast-check.py`

- [x] **2. Full Vue UI Rewrite (51 `.vue` Files)**
  - [x] Update `App.vue` (global `Escape` modal dismissal) and `DashboardLayout.vue` (skip link, initial badge, keyboard/ARIA)
  - [x] Restyle 5 shared components (`AppToast`, `GoalNotificationModal`, `InstallPwa`, `PushNotificationToggle`, `SkeletonLoader`)
  - [x] Restyle all 19 route pages (`Login`, `Register`, `Dashboard`, `Transactions`, `Accounts`, `Budgets`, `Categories`, `Goals`, `Members`, `Ai`, `Calendar`, `ProjectPockets`, `Recurring`, `Reports`, `Settings`, `Shopping`, `ShoppingDetail`, `Assets`, `Scheduler`, `Meals`, `IconsGem`)
  - [x] Restyle 7 `components/assets/*`, 12 `components/scheduler/*`, and 5 `components/meals/*` modules

- [x] **3. Copy, Comment & Repository Hygiene**
  - [x] Clean all em dashes and decorative emojis from `frontend/src/locales/en.json`, `frontend/src/locales/id.json`, and `TransactionsPage.vue` comments
  - [x] Delete 8 obsolete root patch scripts (`fix-brace.js`, `patch-*.js`) after verifying changes live in source
  - [x] Confirm 0 remaining antislop tells via regex scan and valid JSON parsing
  - [x] Apply owner-selected Option B (Family Home Ledger) icon to `favicon.svg`, `favicon.ico`, PWA manifest / `theme-color`, `DashboardLayout.vue`, `LoginPage.vue`, and `RegisterPage.vue`

- [x] **4. Verification, Documentation & Git**
  - [x] Pass `npx vite build` (827 modules + PWA `dist/sw.js`)
  - [x] Complete browser click-through verification across Desktop (`1440x900`), Tablet (`768x1024`), and Mobile (`375x812`) in light & dark themes and `EN`/`ID` locales with 0 console errors
  - [x] Update `graphify update .`, archive plan, sync docs, create `docs/walkthrough_antislop_ui_rewrite.md`, and make clean incremental commits

---

# Tasks Checklist: Hermes WhatsApp 2-Way Integration (Local PC / Zero-Domain)

- [x] **1. Phase 1: Discovery & Planning**
  - [x] Inspect existing FamFin WhatsApp touchpoints (Vue pages, Supabase migrations, Web Push impact)
  - [x] Inspect local Hermes v0.23.2 installation, Baileys bridge auth, Plugin API, and Gateway Hook API
  - [x] Archive previous `implementation_plan.md` and publish combined plan

- [x] **2. Phase 2: Database Migration (Supabase)**
  - [x] Create `supabase/migrations/000041_whatsapp_outbox_queue.sql` (`whatsapp_outbox` table, strict family RLS, 24h TTL)
  - [x] Add `service_role`-only RPCs (`claim_pending_whatsapp_outbox`, `complete_whatsapp_outbox`)
  - [x] Upgrade `generate_summary_notifications()` to enqueue Weekly/Monthly summaries into `whatsapp_outbox`

- [x] **3. Phase 3: Frontend Refactor (Vue 3)**
  - [x] Create `frontend/src/services/whatsappService.js`
  - [x] Refactor `ShoppingPage.vue`, `ShoppingDetailPage.vue`, and `TransactionsPage.vue` to use `whatsappService`
  - [x] Update `SettingsPage.vue` with Hermes WhatsApp test button & recent delivery queue status
  - [x] Add bilingual localization strings in `frontend/src/locales/en.json` and `id.json`

- [x] **4. Phase 4: Hermes Agent Plugin, Gateway Hook & Skill**
  - [x] Build `hermes/plugins/famfin/` (`plugin.yaml`, `__init__.py`, `supabase_client.py`, `tools.py`, `outbox_worker.py`)
  - [x] Build `hermes/hooks/famfin-outbox/` (`HOOK.yaml`, `handler.py`) for automatic startup inside `hermes gateway`
  - [x] Write `hermes/skills/famfin-whatsapp/SKILL.md` for natural 2-way ID/EN WhatsApp finance chat
  - [x] Write `hermes/install-local.ps1` and `hermes/README.md`
  - [x] Write and verify 13 Python unit tests (`hermes/plugins/famfin/tests/test_famfin_plugin.py`)

- [x] **5. Phase 5: Verification, Local Install & Documentation**
  - [x] Run `npm run build` in `frontend/` (verified clean production & PWA build)
  - [x] Install plugin/hook/skill into `%LOCALAPPDATA%\hermes\` and patch `platform_toolsets.whatsapp`
  - [x] Validate `plugin.yaml` and `HOOK.yaml` via Hermes v0.23.2 native loaders
  - [x] Synchronize `docs/task.md`, `docs/implementation_plan.md`, write `docs/walkthrough_hermes_whatsapp_integration.md`, and update Graphify

---

# Tasks Checklist: Shopping Plan Quantity (Qty) & Unit Support

- [x] **1. Database Schema & Migration**
  - [x] Create `supabase/migrations/000040_add_qty_and_unit_to_shopping_items.sql`
  - [x] Update unified migration reference

- [x] **2. Frontend Service Layer & Graceful Fallback**
  - [x] Update `shoppingService.js` to support `qty` and `unit` with automatic fallback if column does not exist
  - [x] Update `shoppingPlanService.js` `createFromReceipt` to forward `qty` and `unit`
  - [x] Verify `mealPlanService.js` and `pantryService.js` quantity integration

- [x] **3. UI Components & Pages**
  - [x] Add Quantity & Unit inputs with quick unit pills to Add/Edit Item modal in `ShoppingDetailPage.vue`
  - [x] Add smart item name parser for quantity/unit detection (e.g. "Tomato 1kg" -> Name: Tomato, Qty: 1, Unit: kg)
  - [x] Render Quantity & Unit badges in Desktop list and Mobile cards view
  - [x] Format WhatsApp checkout summary message to include item quantity and unit

- [x] **4. Localization & Verification**
  - [x] Add bilingual translation strings in `en.json` and `id.json`
  - [x] Run `npm run build` to verify frontend compilation
  - [x] Verify functionality on desktop and mobile viewports

---

# Tasks Checklist: Family Scheduler Integration into Finance Family

- [x] **1. Phase 1: Planning & Dependencies**
  - [x] Analyze `scheduler-family` architecture and repository structure
  - [x] Archive previous `implementation_plan.md` to `scratch/old_plan_2026_09_21.md`
  - [x] Obtain user approval on `implementation_plan.md`
  - [x] Install required frontend dependencies (`dexie`, `date-fns`, `lucide-vue-next`)

- [x] **2. Phase 2: Database Schema & Supabase Migration**
  - [x] Create `supabase/migrations/000035_family_scheduler.sql`
  - [x] Define `task_categories`, `tasks`, `task_reminders`, `task_recurrences` tables scoped to `family_id`
  - [x] Add foreign key to `members` table (`assigned_member_id`)
  - [x] Configure RLS policies using `public.get_auth_family_id()`
  - [x] Add default category seeding trigger/function

- [x] **3. Phase 3: Offline-First Storage & Service Engine**
  - [x] Implement Dexie DB in `frontend/src/db/schedulerDatabase.js`
  - [x] Create repositories (`taskRepository.js`, `categoryRepository.js`, `reminderRepository.js`)
  - [x] Create date utilities in `frontend/src/utils/schedulerDate.js`
  - [x] Implement `audioService.js` (Web Audio API synthesizer chimes)
  - [x] Implement `reminderService.js` (interval checker & active alarm trigger)
  - [x] Implement `schedulerSyncService.js` (Supabase background sync with Dexie)

- [x] **4. Phase 4: Pinia State Stores**
  - [x] Implement `schedulerTask.js` store (tasks, active view, filtering, CRUD)
  - [x] Implement `schedulerCategory.js` store (categories, colors, icons)
  - [x] Implement `schedulerAlarm.js` store (active alarms, snooze, dismiss)

- [x] **5. Phase 5: UI Views & Components (`components/scheduler/`)**
  - [x] Build `DayView.vue` (24-hour timeline + live "NOW" indicator)
  - [x] Build `WeekView.vue` (7-day strip + task cards)
  - [x] Build `MonthView.vue` (month calendar grid + category dots)
  - [x] Build `AgendaView.vue` (chronological list)
  - [x] Build `TaskCard.vue` (touch card, priority badge, member avatar, 1-tap checkbox)
  - [x] Build `TaskFormModal.vue` (create/edit task with member assignment & reminders)
  - [x] Build `TaskDetailModal.vue` (details modal)
  - [x] Build `AlarmModal.vue` (Web Audio alarm alert with snooze)
  - [x] Build `CategoryManageModal.vue` (category management)
  - [x] Create `frontend/src/pages/SchedulerPage.vue` (unified hub with calendar & task tabs)

- [x] **6. Phase 6: Layout, Navigation & Cross-App Integration**
  - [x] Register `/scheduler` route in `frontend/src/router/index.js`
  - [x] Add Scheduler item to `DashboardLayout.vue` sidebar & mobile navigation
  - [x] Mount global `AlarmModal.vue` and start reminder watcher
  - [x] Add "Today's Schedule & Chores" widget to `DashboardPage.vue`
  - [x] Add i18n localization in `frontend/src/locales/en.json` and `id.json`

- [x] **7. Phase 7: Google Calendar 2-Way Synchronization**
  - [x] Port `googleCalendarService.js` (GIS OAuth 2.0, event CRUD, 2-way sync, web export link, .ics export)
  - [x] Port `googleCalendar.js` Pinia store (account state, calendars, auto-sync, simulator)
  - [x] Create `GoogleCalendarModal.vue` configuration dialog (OAuth & Client ID setup)
  - [x] Add Google Calendar toggle in `TaskFormModal.vue` and direct calendar export & badges in `TaskDetailModal.vue`
  - [x] Add Google Calendar controls in `SchedulerPage.vue` and `SettingsPage.vue`
  - [x] Add Notification permission banner (`NotificationBanner.vue`) & sound test controls
  - [x] Add localization strings for Google Calendar in `en.json` and `id.json`

- [x] **8. Phase 8: Verification & Documentation**
  - [x] Run `npm run build` to verify clean build
  - [x] Test Google Calendar connection & sync workflow
  - [x] Update walkthrough artifact and knowledge graph

---

# Tasks Checklist: Smart Meal Planner & Pantry Inventory System

- [x] **1. Phase 1: Planning & Database Schema (Supabase)**
  - [x] Create implementation plan & archive previous plan to `scratch/old_plan_2026_09_22.md`
  - [x] Obtain user approval on implementation plan
  - [x] Write migration `supabase/migrations/000036_smart_meal_planner_and_pantry.sql` (`pantry_items`, `meal_plans`, `recipes` with RLS)

- [x] **2. Phase 2: Services & State Stores**
  - [x] Create `pantryService.js` (CRUD, storage zone filters, low stock & expiry querying)
  - [x] Create `mealPlanService.js` (week planner, meal slot CRUD, export missing ingredients to shopping list)
  - [x] Create `recipeService.js` (favorites, AI recipe generation from pantry via `aiService`)
  - [x] Create Pinia stores: `pantry.js` and `mealPlan.js`

- [x] **3. Phase 3: UI Components (`components/meals/`)**
  - [x] Build `PantryItemModal.vue` (add/edit pantry item with Fridge/Freezer/Pantry zones & expiry picker)
  - [x] Build `MealPlanModal.vue` (slot modal with date, meal type, cook member, and ingredients)
  - [x] Build `AiRecipeModal.vue` (*"Masak Apa Dari Kulkas?"* interactive recipe generator)
  - [x] Build `RecipeDetailModal.vue` (cooking steps, servings, ingredients pantry status)
  - [x] Build `ExportShoppingModal.vue` (1-click export missing meal ingredients to shopping plan)

- [x] **4. Phase 4: Master Page & Cross-App Integration**
  - [x] Create `frontend/src/pages/MealsPage.vue` (Weekly Meal Board, Pantry Inventory, Recipe Box, Expiry Alert Ribbon)
  - [x] Register `/meals` route in `router/index.js`
  - [x] Add sidebar navigation link in `DashboardLayout.vue`
  - [x] Add "Today's Menu & Expiring Groceries" dual widget to `DashboardPage.vue`
  - [x] Add 1-tap restock action in `ShoppingDetailPage.vue` (Shopping -> Pantry synergy)
  - [x] Add localization strings in `en.json` and `id.json`

- [x] **5. Phase 5: Verification, Walkthrough & Knowledge Graph**
  - [x] Run `npm run build` to ensure clean build (100% successful bundle)
  - [x] Execute automated background test suite (`frontend/scripts/test_meals_pure.js` - 6/6 tests passing)
  - [x] Update knowledge graph (`graphify update .`)
  - [x] Write walkthrough document (`docs/walkthrough_smart_meal_planner_and_pantry.md`)

- [x] **6. Phase 6: Post-Launch Accessibility & Schema Refinements**
  - [x] Fix dark mode contrast for "View Cooking Steps" button, instructions list, and chef tips
  - [x] Fix recipe saving schema cache error via resilient fallback in `recipeService.js` and migration `000037_add_recipe_details.sql`
  - [x] Make migration `000036_smart_meal_planner_and_pantry.sql` idempotent (`DROP POLICY IF EXISTS`)
  - [x] Fix Recipe Detail modal scrolling (`overflow-y: auto !important`) and add chef tips display

- [x] **7. Phase 7: Mobile PWA Responsiveness & Touch UX Optimization**
  - [x] Configure PWA safe-area viewport (`viewport-fit=cover` in `frontend/index.html`)
  - [x] Add global safe-area inset padding and modal height constraints (`max-height: 94vh`) in `frontend/src/style.css`
  - [x] Prevent iOS Safari auto-zoom by enforcing 16px font size on inputs
  - [x] Optimize `MealsPage.vue`:
    - [x] Add mobile day selector pill strip (`Hari Ini / Today`, `Semua Hari / All Days`, and day pills)
    - [x] Eliminate 3,000px+ vertical scroll on mobile by defaulting to Today's meals and setting column height to `auto`
    - [x] Convert navigation tabs into horizontal touch-scroll strip (`overflow-x: auto`)
    - [x] Make pantry & recipe grids single-column on mobile viewports
    - [x] Enlarge stepper touch targets to 34px for easy thumb tapping
  - [x] Optimize `SchedulerPage.vue`:
    - [x] Convert view switcher (`Day`, `Week`, `Month`, `Agenda`, `Filtered List`) into horizontal touch scroll strip
    - [x] Adjust Floating Action Button (`.scheduler-fab`) to thumb-level with safe-area bottom support
  - [x] Optimize Scheduler Sub-views:
    - [x] Make DayView slot task titles responsive (`max-width: 160px` on small phones)
    - [x] Enlarge TaskCard checkbox wrapper tap target to 36x36px to prevent accidental card navigation
  - [x] Optimize Meals Modals:
    - [x] Add 2-column grid fallback for MealPlan slot buttons on screens $\le 420px$
    - [x] Add responsive button sizing in AiRecipe modal
  - [x] Verify production bundle (`npm run build` exits 0 with 78 precached PWA items)
  - [x] Verify automated background tests (`node frontend/scripts/test_meals_pure.js` passes 6/6)

- [x] **8. Phase 8: 20 Pre-Launch Security Checks & Hardening**
  - [x] 1. API key aman (Supabase publishable key on client, Gemini keys isolated in DB per family)
  - [x] 2. env jangan public (`.env` & `.env.production` ignored in git; only `VITE_` exposed in bundle)
  - [x] 3. No hardcode secret (Scanned codebase; sanitized VAPID private key in `deploy/push-endpoint.js`)
  - [x] 4. Cek secret di Git (Git history and `git ls-files` verified clean of secrets)
  - [x] 5. Debug mode OFF (`sourcemap: false` and esbuild drop `console` & `debugger` on production build)
  - [x] 6. Error jangan bocor (Clean toast errors; no database schema or raw stack leaks)
  - [x] 7. Validasi input (HTML5 constraints + database `CHECK (amount > 0)` on transactions & budgets)
  - [x] 8. Sanitasi input (String trimming, safe escaping, PostgREST parameterization)
  - [x] 9. Anti SQL injection (PostgREST parameterized queries, static PL/pgSQL triggers)
  - [x] 10. Anti XSS (Vue mustache auto-escaping; HTML entities sanitized before markdown in `AiPage.vue`)
  - [x] 11. Server-side auth (Supabase Auth JWT verification enforced at PostgREST API gateway)
  - [x] 12. Cek akses user (Enforced RLS across all tables; added `trg_protect_profile_fields` against family_id tampering)
  - [x] 13. Role admin aman (Immutable profile role trigger prevents privilege escalation)
  - [x] 14. DB jangan public (Direct DB port 5432 blocked/restricted; HTTPS 443 API only)
  - [x] 15. DB permission ketat (Revoked `system_settings` client access; set `search_path = public, pg_temp` on RPCs)
  - [x] 16. Hash password (Supabase Auth industry-standard bcrypt/Argon2id hashing)
  - [x] 17. Session aman (JWT with automatic background refresh token rotation)
  - [x] 18. Reset password aman (PKCE one-time token email flow + password confirmation matching)
  - [x] 19. Batasi upload file (10MB client limit, 5MB Supabase Storage limit, image MIME whitelist)
  - [x] 20. Scan upload file (HTML5 Canvas re-encoding to JPEG strips EXIF and executes clean re-serialization)

- [x] **9. Phase 9: Comprehensive README & Technical Documentation Update**
  - [x] Update root `README.md` with full product ecosystem, Scheduler & Chores, Smart Meal Planner & Pantry Hub, PWA offline capabilities, route navigation map, and deployment setup
  - [x] Update `frontend/README.md` with modern tech stack table, complete directory map, Pinia state stores reference, Dexie.js offline-first sync architecture, and client-side integrity patterns

---

# Tasks Checklist: Full Audit & Double-Submit Protection on All CRUD Buttons

- [x] **1. Audit & Protect Core Financial Modules**
  - [x] `TransactionsPage.vue`: Guard `saveTransaction()` synchronously before budget pre-check; guard `saveTransfer()`; guard `doSaveTransaction()`.
  - [x] `AccountsPage.vue`: Add `saving` and `deleting` refs; guard `save()` and `doDelete()`; bind `:disabled` with spinners on submit and delete buttons.
  - [x] `CategoriesPage.vue`: Add `saving` and `deleting` refs; guard `save()` and `doDelete()`; bind `:disabled` with spinners.
  - [x] `BudgetsPage.vue`: Add `saving` and `deleting` refs; guard `save()` and `doDelete()`; bind `:disabled` with spinners.
  - [x] `GoalsPage.vue`: Guard `save()`, `doContribute()`, and `doDelete()` with early returns; bind `:disabled` states.
  - [x] `ProjectPocketsPage.vue`: Guard `saveExpense()`, `deleteExpense()`, and `markPocketAsDone()`; bind `:disabled="saving"` on actions.
  - [x] `RecurringPage.vue`: Add `saving`, `deleting`, and `updatingId` refs; guard `save()`, `doDelete()`, and `toggleActive()`.
- [x] **2. Audit & Protect Shopping & Life Management Modules**
  - [x] `ShoppingPage.vue`: Guard `savePlan()` and `doDeletePlan()` with early returns.
  - [x] `ShoppingDetailPage.vue`: Guard `saveItem()`, `doDeleteItem()`, `processCheckout()`, and `restockAllToPantry()`.
  - [x] `MembersPage.vue`: Add `saving` and `deleting` refs; guard `save()` and `doDelete()`; bind `:disabled` states.
  - [x] `SettingsPage.vue`: Guard all key save functions (`saveGeminiKey`, `saveDeepSeekKey`, `saveGroqKey`, `saveOpenRouterKey`, `saveWhatsAppGroupId`, `changePassword`).
  - [x] `LoginPage.vue` & `RegisterPage.vue`: Guard `handleLogin()` and `handleRegister()` with early return guards.
- [x] **3. Audit & Protect Scheduler & Meals Hub**
  - [x] `TaskFormModal.vue`: Set `isSubmitting.value = true` in `handleSubmit()`; add early return guard.
  - [x] `CategoryManageModal.vue`: Add `isSubmitting` / `isDeleting` guards to `handleAddCategory()` and `handleDelete()`.
  - [x] `SchedulerPage.vue`: Guard `handleSaveTask()`, `handleCreateCategory()`, and `handleDeleteTask()`.
  - [x] `PantryItemModal.vue`: Guard `handleSubmit()` against double submit.
  - [x] `MealPlanModal.vue`: Guard `handleSubmit()` against double submit.
  - [x] `ExportShoppingModal.vue`: Guard `handleSubmit()` against double submit.
  - [x] `AiRecipeModal.vue`: Guard `saveToRecipeBox()` with early return.
  - [x] `MealsPage.vue`: Add `isDeleting` ref and guard to `executeDelete()`; bind `:disabled="isDeleting"`; guard `handleAiSaveRecipe()`, `handleSavePantryItem()`, and `handleSaveMealPlan()`.
- [x] **4. Verification & Build Integrity**
  - [x] Run `npm run build` to verify clean compilation with zero bundling errors.
  - [x] Update knowledge graph (`graphify update .`).

---

# Tasks Checklist: Household Assets, Vehicle/Home Maintenance & Warranty Tracker

- [x] **1. Phase 1: Planning, Schema Design & Database Migration**
  - [x] Archive previous `implementation_plan.md` to `scratch/old_plan_2026_09_28.md`
  - [x] Create detailed implementation plan in `docs/implementation_plan.md`
  - [x] Obtain user approval on implementation plan
  - [x] Write migration `supabase/migrations/000039_household_assets_and_maintenance.sql`:
    - [x] `public.assets` table (vehicles, appliances, electronics, furniture, property fixtures)
    - [x] `public.asset_warranties` table (warranty policies, expiration dates, proof documents)
    - [x] `public.asset_maintenance_schedules` table (recurring service rules by time/odometer)
    - [x] `public.asset_maintenance_logs` table (service logs, costs, invoices, linked transaction)
    - [x] Row Level Security (RLS) policies scoped to `public.get_auth_family_id()`
    - [x] Auto-advance schedule trigger `trg_update_maintenance_schedule_on_log`

- [x] **2. Phase 2: Service & State Stores**
  - [x] Implement `frontend/src/services/assetService.js` (CRUD, expense cross-posting, scheduler sync)
  - [x] Implement `frontend/src/stores/assets.js` (Pinia store, KPIs, filters, computed queries)

- [x] **3. Phase 3: UI Components (`components/assets/`)**
  - [x] Build `AssetCard.vue` (visual card with specs, custodian, warranty status, maintenance preview)
  - [x] Build `AssetModal.vue` (asset create/edit modal with vehicle-specific fields and image upload)
  - [x] Build `AssetDetailModal.vue` (360° asset overview with specs, warranty, maintenance timeline, total spend)
  - [x] Build `MaintenanceScheduleModal.vue` (define recurring service intervals, costs, assignees)
  - [x] Build `MaintenanceLogModal.vue` (service log with invoice upload & 1-tap ledger expense integration)
  - [x] Build `WarrantyModal.vue` (warranty policy form with document upload)
  - [x] Build `AssetFilterBar.vue` (category chips, search, and status filters)

- [x] **4. Phase 4: Master Page & Mobile Touch Layout**
  - [x] Create `frontend/src/pages/AssetsPage.vue` with 4 core tabs:
    - [x] Tab 1: All Assets (Inventory grid/list with filters)
    - [x] Tab 2: Maintenance Schedules (Due soon, overdue, upcoming)
    - [x] Tab 3: Service History (Chronological service logs with costs & invoices)
    - [x] Tab 4: Warranties Hub (Active, expiring soon, expired, claim docs)
  - [x] Implement mobile-responsive touch layout (`d-md-none`) with touch pills and action drawers

- [x] **5. Phase 5: Navigation, Dashboard & Alerts Hub Integration**
  - [x] Register `/assets` route in `frontend/src/router/index.js`
  - [x] Add "Assets & Maintenance" nav item in `frontend/src/layouts/DashboardLayout.vue` sidebar & mobile drawer
  - [x] Add compact "Maintenance Due & Expiring Warranties" card to `frontend/src/pages/DashboardPage.vue`
  - [x] Extend `pushDispatcherService.js` with `MAINTENANCE_DUE` and `WARRANTY_EXPIRING` templates
  - [x] Add comprehensive bilingual localization in `frontend/src/locales/en.json` and `id.json`

- [x] **6. Phase 6: Cross-App Synergy Verification**
  - [x] Test maintenance-to-expense ledger integration (posting transaction with account deduction)
  - [x] Test maintenance-to-scheduler sync (generating chore/task for family member)
  - [x] Test warranty expiration calculation and alerts

- [x] **7. Phase 7: Verification, Documentation & Knowledge Graph**
  - [x] Run `npm run build` to verify clean bundle
  - [x] Create automated test script (`frontend/scripts/test_assets_pure.js`) to verify domain invariants (6/6 passing)
  - [x] Update knowledge graph (`graphify update .`)
  - [x] Create walkthrough documentation (`docs/walkthrough_household_assets_and_maintenance.md`)




