"""Hermes Gateway hook that launches the FamFin whatsapp_outbox background worker."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger("hermes.hook.famfin_outbox")


def _resolve_plugins_root() -> Path:
    try:
        from hermes_constants import get_hermes_home  # type: ignore

        return Path(get_hermes_home()) / "plugins"
    except Exception:
        # hooks/famfin-outbox/handler.py -> <hermes_home>/plugins
        return Path(__file__).resolve().parents[2] / "plugins"


async def handle(event_type: str, context: Dict[str, Any]) -> None:
    """Fired by Hermes Gateway on gateway:startup (inside the running asyncio loop)."""
    if event_type != "gateway:startup":
        return

    plugins_root = _resolve_plugins_root()
    if not (plugins_root / "famfin" / "outbox_worker.py").exists():
        logger.warning(
            "famfin-outbox hook: plugin not found under %s; skipping worker start",
            plugins_root,
        )
        return

    root_str = str(plugins_root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)

    try:
        from famfin.outbox_worker import ensure_outbox_worker_started  # type: ignore

        task = ensure_outbox_worker_started()
        if task is not None:
            logger.info("famfin-outbox hook: outbox worker active on gateway loop")
    except Exception as exc:
        logger.error("famfin-outbox hook: failed to start worker: %s", exc)
