# Walkthrough — Hermes Agent 2-Way WhatsApp Integration (Local PC / Zero-Domain)

## Overview
Replaced the legacy Heroku `whatsapp-web.js` HTTP webhook (`https://finance-family-3ac25ba9b522.herokuapp.com/api/notify`) with a zero-domain, 2-way WhatsApp integration powered by **Hermes Agent (Baileys QR)** running on the user's local PC.

All communication between FamFin (GitHub Pages / Supabase Cloud) and Hermes (local PC) uses outbound **HTTPS port 443** — requiring **no public domain, no port forwarding, no Cloudflare Tunnel/ngrok, and no client-exposed `VITE_WA_API_KEY`**.

---

## What Changed

### 1. Supabase Outbox Queue & Summary Engine
- **`supabase/migrations/000041_whatsapp_outbox_queue.sql`**:
  - Added `public.whatsapp_outbox` with strict multi-tenant RLS (`authenticated` can only `SELECT`/`INSERT` `pending` rows for their own `family_id`; `service_role` manages status transitions).
  - Enforced **24-hour TTL** (`expires_at = NOW() + INTERVAL '24 hours'`): messages queued while the local PC is asleep/offline auto-deliver within 24 hours and auto-expire afterward.
  - Added `service_role`-only `SECURITY DEFINER` RPCs:
    - `public.claim_pending_whatsapp_outbox(p_family_id, p_limit, p_stale_seconds)` — atomically expires stale rows, reclaims timed-out claims, and locks the next batch via `FOR UPDATE SKIP LOCKED`.
    - `public.complete_whatsapp_outbox(p_id, p_success, p_error)` — marks `sent`, retries to `pending`, or transitions to `failed`/`expired`.
  - Upgraded `public.generate_summary_notifications(p_period)` (`pg_cron` weekly/monthly summaries) to enqueue directly into `whatsapp_outbox` with idempotency keys instead of calling Heroku via `pg_net`.

### 2. Vue 3 Frontend Refactor
- **`frontend/src/services/whatsappService.js`**:
  - Centralized `queueMessage()`, `sendTestMessage()`, and `listRecentOutbox()`, with phone number normalization (`08xxx` → `628xxx`), idempotency handling (`23505`), and clear fallback guidance if migration `000041` is pending.
- **Refactored 3 Notification Call Sites**:
  - `frontend/src/pages/ShoppingPage.vue` (`shopping_created`)
  - `frontend/src/pages/ShoppingDetailPage.vue` (`shopping_checkout` with per-plan idempotency key)
  - `frontend/src/pages/TransactionsPage.vue` (`budget_alert`, now bilingual `id`/`en`)
- **Enhanced Settings UI & Locales**:
  - `frontend/src/pages/SettingsPage.vue`: Updated WhatsApp card for Hermes Baileys QR, added 1-click **"Send Test via Hermes"** button, and added a live **Recent Hermes Delivery Queue** status list (`sent` / `pending` / `processing` / `failed` / `expired`).
  - `frontend/src/locales/en.json` & `frontend/src/locales/id.json`: Added bilingual copy for the new controls and statuses.
- **Regression Preservation**:
  - `frontend/src/services/pushDispatcherService.js` (PWA Web Push `/api/push`) was intentionally left untouched.

### 3. Native Hermes Plugin, Gateway Hook & Skill (`hermes/`)
- **`hermes/plugins/famfin/`** (pure Python standard library — zero external pip installs):
  - `plugin.yaml` & `__init__.py`: Native Hermes v0.23+ plugin (`kind: standalone`, toolset `famfin`).
  - `supabase_client.py`: HTTPS `443` PostgREST & RPC client hard-scoped to `FAMFIN_FAMILY_ID` with `Decimal` amount parsing and secret redaction.
  - `tools.py`: 11 structured 2-way tools (`famfin_get_overview`, `famfin_list_reference_data`, `famfin_list_transactions`, `famfin_check_budget`, `famfin_add_transaction`, `famfin_transfer`, `famfin_list_shopping_plans`, `famfin_create_shopping_plan`, `famfin_add_shopping_items`, `famfin_update_shopping_item`, `famfin_outbox_status`). Respects PostgreSQL balance triggers, `check_budget_guardrail`, `handle_transfer_transaction`, and locked shopping plan invariants.
  - `outbox_worker.py`: Supervised background poller delivering outbox rows via Hermes's official `_registry_standalone_send("whatsapp", ...)` while holding claims cleanly whenever WhatsApp is not yet enabled/paired.
  - `tests/test_famfin_plugin.py`: 13 unit tests covering money invariants, cross-family isolation, error secret redaction, locked shopping plans, outbox delivery/failure handling, and plugin registration.
- **`hermes/hooks/famfin-outbox/`**:
  - `HOOK.yaml` & `handler.py`: Automatically starts the singleton outbox worker when `hermes gateway` emits `gateway:startup`.
- **`hermes/skills/famfin-whatsapp/SKILL.md`**:
  - Guides natural Indonesian/English WhatsApp financial conversations, Rupiah formatting, ambiguity confirmation, and Group ID lookup.
- **`hermes/install-local.ps1` & `hermes/README.md`**:
  - Idempotent Windows installer (installed to `%LOCALAPPDATA%\hermes\` and added `famfin` to `platform_toolsets.whatsapp` in `config.yaml`).

---

## Verification Performed
- **Python Unit Tests**: `13/13` passed (`0.016s`) on Hermes bundled Python `3.14.9`.
- **Hermes Native Loader Verification**:
  - `parse_manifest_file` confirmed `famfin 1.0.0 kind=standalone tools=11`.
  - `gateway.hooks._load_hook_dir` confirmed `famfin-outbox ['gateway:startup'] True`.
- **Frontend Production & PWA Build**: `npm run build` in `frontend/` passed (`✓ built in 2.36s`, PWA service worker generated cleanly, zero remaining `herokuapp.com/api/notify` references in `frontend/src`).
- **Local Hermes Installation**: Executed `.\hermes\install-local.ps1` — installed `plugins\famfin`, `hooks\famfin-outbox`, `skills\famfin-whatsapp`, patched `platform_toolsets.whatsapp`, and passed AST syntax verification.
- **NOT VERIFIED YET (Requires User Action)**:
  - Live Supabase migration execution (`000041_whatsapp_outbox_queue.sql` — port 5432 blocked on Office Ethernet; apply via Supabase Dashboard SQL Editor).
  - Live WhatsApp QR pairing, setting `FAMFIN_*` secrets in `%LOCALAPPDATA%\hermes\.env`, and end-to-end WhatsApp message delivery test after restarting Hermes Gateway.
