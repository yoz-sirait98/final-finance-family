"""Hermes Agent plugin for Final Finance Family (FamFin) 2-way WhatsApp integration."""

from __future__ import annotations

import logging

from .outbox_worker import stop_outbox_worker
from .tools import register_tools

logger = logging.getLogger("hermes.plugin.famfin")


def register(ctx) -> None:
    """Hermes plugin entry point — registers all famfin_* tools and cleanup hook."""
    register_tools(ctx)
    ctx.on_unload(stop_outbox_worker)
    logger.info("famfin plugin registered")


__all__ = ["register", "register_tools"]
