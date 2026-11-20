"""Background worker that polls Supabase public.whatsapp_outbox over HTTPS (443)
and delivers notifications through Hermes Agent's official WhatsApp Baileys sender.

Design properties:
- Zero domain / zero tunnel / zero inbound ports on local PC.
- Does NOT claim rows until Hermes WhatsApp platform is enabled in GatewayConfig.
- Uses atomic claim_pending_whatsapp_outbox RPC (FOR UPDATE SKIP LOCKED + 24h TTL).
- Exponential backoff on network or bridge outage; singleton task guard.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple

from .supabase_client import (
    FamFinConfig,
    SupabaseRestClient,
    load_config,
    normalize_phone_digits,
)

logger = logging.getLogger("hermes.plugin.famfin.outbox")

SenderFn = Callable[[str, str], Awaitable[Dict[str, Any]]]

_worker_task: Optional[asyncio.Task] = None
_whatsapp_disabled_logged: bool = False
_unconfigured_logged: bool = False


def _load_whatsapp_pconfig() -> Tuple[bool, Any]:
    """Return (enabled, pconfig) from Hermes GatewayConfig."""
    try:
        from gateway.config import Platform, load_gateway_config  # type: ignore

        cfg = load_gateway_config()
        pconfig = cfg.platforms.get(Platform.WHATSAPP)
        if pconfig is not None and getattr(pconfig, "enabled", False):
            return True, pconfig
        return False, None
    except Exception as exc:
        logger.debug("famfin-outbox: could not read Hermes gateway config: %s", exc)
        return False, None


async def _hermes_whatsapp_send(chat_id: str, message: str) -> Dict[str, Any]:
    """Send a text message through Hermes's official WhatsApp standalone sender."""
    enabled, pconfig = _load_whatsapp_pconfig()
    if not enabled or pconfig is None:
        return {"error": "Hermes WhatsApp platform is not enabled"}

    from gateway.outbound.senders import _registry_standalone_send  # type: ignore

    result = await _registry_standalone_send("whatsapp", pconfig, chat_id, message)
    if isinstance(result, dict):
        return result
    return {"error": f"Unexpected WhatsApp sender return type: {type(result).__name__}"}


def _extract_targets(row: Dict[str, Any]) -> List[str]:
    """Extract normalized WhatsApp chat targets (group JID or E.164 phone numbers)."""
    target_type = str(row.get("target_type") or "").strip().lower()
    if target_type == "group":
        gid = str(row.get("target_group_id") or "").strip()
        return [gid] if gid else []
    if target_type == "numbers":
        raw_nums = row.get("target_numbers") or []
        if isinstance(raw_nums, str):
            raw_nums = [raw_nums]
        out: List[str] = []
        seen = set()
        for num in raw_nums:
            norm = normalize_phone_digits(str(num))
            if norm and norm not in seen:
                seen.add(norm)
                out.append(norm)
        return out
    return []


async def process_outbox_once(
    *,
    client: Optional[SupabaseRestClient] = None,
    sender_fn: Optional[SenderFn] = None,
    batch_limit: int = 10,
    stale_seconds: int = 120,
    require_whatsapp_enabled: bool = True,
) -> Dict[str, int]:
    """Claim and process one batch of pending whatsapp_outbox rows."""
    global _whatsapp_disabled_logged, _unconfigured_logged

    cfg: FamFinConfig = client.config if client is not None else load_config()
    if not cfg.is_configured:
        if not _unconfigured_logged:
            logger.info(
                "famfin-outbox: waiting for FAMFIN_SUPABASE_URL, "
                "FAMFIN_SUPABASE_SERVICE_ROLE_KEY, and FAMFIN_FAMILY_ID."
            )
            _unconfigured_logged = True
        return {"claimed": 0, "sent": 0, "failed": 0}
    _unconfigured_logged = False

    if require_whatsapp_enabled:
        wa_enabled, _ = _load_whatsapp_pconfig()
        if not wa_enabled:
            if not _whatsapp_disabled_logged:
                logger.info(
                    "famfin-outbox: Hermes WhatsApp platform is currently disabled; "
                    "holding outbox claims until WhatsApp is enabled & paired."
                )
                _whatsapp_disabled_logged = True
            return {"claimed": 0, "sent": 0, "failed": 0}
        _whatsapp_disabled_logged = False

    rest = client or SupabaseRestClient(cfg)
    send = sender_fn or _hermes_whatsapp_send

    rows = await rest.rpc(
        "claim_pending_whatsapp_outbox",
        {
            "p_family_id": cfg.family_id,
            "p_limit": batch_limit,
            "p_stale_seconds": stale_seconds,
        },
    )
    if not isinstance(rows, list) or not rows:
        return {"claimed": 0, "sent": 0, "failed": 0}

    sent_count = 0
    failed_count = 0

    for row in rows:
        row_id = row.get("id")
        message = str(row.get("message") or "").strip()
        targets = _extract_targets(row)

        if not row_id:
            continue
        if not message or not targets:
            await rest.rpc(
                "complete_whatsapp_outbox",
                {
                    "p_id": row_id,
                    "p_success": False,
                    "p_error": "Invalid outbox row: missing message or target",
                },
            )
            failed_count += 1
            continue

        errors: List[str] = []
        for target in targets:
            try:
                res = await send(target, message)
                if not (isinstance(res, dict) and res.get("success") and not res.get("error")):
                    err_text = (
                        str(res.get("error"))
                        if isinstance(res, dict) and res.get("error")
                        else "WhatsApp bridge returned unsuccessful response"
                    )
                    errors.append(f"{target}: {err_text}")
            except Exception as exc:
                errors.append(f"{target}: {exc}")

        if not errors:
            await rest.rpc(
                "complete_whatsapp_outbox",
                {"p_id": row_id, "p_success": True, "p_error": None},
            )
            sent_count += 1
            logger.info(
                "famfin-outbox: delivered %s (event=%s, targets=%d)",
                row_id,
                row.get("event_type", "general"),
                len(targets),
            )
        else:
            err_summary = "; ".join(errors)[:950]
            await rest.rpc(
                "complete_whatsapp_outbox",
                {"p_id": row_id, "p_success": False, "p_error": err_summary},
            )
            failed_count += 1
            logger.warning(
                "famfin-outbox: delivery failed for %s: %s", row_id, err_summary
            )

    return {"claimed": len(rows), "sent": sent_count, "failed": failed_count}


async def outbox_worker_loop() -> None:
    """Long-running supervised poll loop inside hermes gateway."""
    backoff_s = 0.0
    logger.info("famfin-outbox: background worker started")
    try:
        while True:
            cfg = load_config()
            base_interval = cfg.poll_seconds
            try:
                stats = await process_outbox_once()
                backoff_s = 0.0
                # If a full batch was drained, check again quickly to flush bursts
                sleep_s = 1.0 if stats.get("claimed", 0) >= 10 else base_interval
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                backoff_s = min(60.0, max(base_interval, backoff_s * 2.0 or base_interval))
                logger.warning(
                    "famfin-outbox: poll cycle failed (%s); retrying in %.1fs",
                    exc,
                    backoff_s,
                )
                sleep_s = backoff_s

            await asyncio.sleep(sleep_s)
    except asyncio.CancelledError:
        logger.info("famfin-outbox: background worker stopped")
        raise


def ensure_outbox_worker_started() -> Optional[asyncio.Task]:
    """Start the singleton outbox worker on the running asyncio loop (idempotent)."""
    global _worker_task
    if _worker_task is not None and not _worker_task.done():
        return _worker_task
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        logger.debug("famfin-outbox: no running asyncio loop; worker not started")
        return None
    _worker_task = loop.create_task(outbox_worker_loop(), name="famfin:outbox_worker")
    return _worker_task


def stop_outbox_worker() -> None:
    """Cancel the running outbox worker if active."""
    global _worker_task
    if _worker_task is not None and not _worker_task.done():
        _worker_task.cancel()
    _worker_task = None
