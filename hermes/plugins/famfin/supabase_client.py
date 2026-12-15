"""Pure-stdlib HTTPS PostgREST & RPC client for Final Finance Family (Supabase).

Uses only Python standard library (urllib.request + asyncio.to_thread) so the
plugin requires zero extra pip packages inside Hermes Agent's bundled Python.
All operations communicate strictly over HTTPS (port 443) and are hard-scoped
to FAMFIN_FAMILY_ID.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _read_secret(name: str, default: str = "") -> str:
    """Read profile-scoped secret from Hermes when available, else process env."""
    try:
        from agent.secret_scope import get_secret  # type: ignore

        val = get_secret(name, default)
        if val:
            return str(val).strip()
    except Exception:
        pass
    return str(os.environ.get(name, default) or "").strip()


@dataclass(frozen=True)
class FamFinConfig:
    supabase_url: str
    service_role_key: str
    family_id: str
    poll_seconds: float = 5.0
    default_member_id: Optional[int] = None
    timezone_name: str = "Asia/Jakarta"

    @property
    def is_configured(self) -> bool:
        return bool(
            self.supabase_url.startswith("https://")
            and self.service_role_key
            and UUID_RE.fullmatch(self.family_id)
        )

    def today_iso(self) -> str:
        try:
            tz = ZoneInfo(self.timezone_name)
        except (ZoneInfoNotFoundError, Exception):
            # Fallback to WIB (UTC+7) if tzdata is missing on minimal Windows builds
            tz = timezone(timedelta(hours=7))
        return datetime.now(tz).strftime("%Y-%m-%d")


def load_config() -> FamFinConfig:
    """Load current profile's FamFin configuration without caching stale secrets."""
    url = _read_secret("FAMFIN_SUPABASE_URL").rstrip("/")
    key = _read_secret("FAMFIN_SUPABASE_SERVICE_ROLE_KEY")
    family_id = _read_secret("FAMFIN_FAMILY_ID")

    raw_poll = _read_secret("FAMFIN_OUTBOX_POLL_SECONDS", "5")
    try:
        poll_seconds = max(2.0, min(300.0, float(raw_poll)))
    except ValueError:
        poll_seconds = 5.0

    raw_member = _read_secret("FAMFIN_DEFAULT_MEMBER_ID", "")
    default_member_id: Optional[int] = None
    if raw_member.isdigit():
        default_member_id = int(raw_member)

    tz_name = _read_secret("FAMFIN_TIMEZONE", "Asia/Jakarta") or "Asia/Jakarta"
    return FamFinConfig(
        supabase_url=url,
        service_role_key=key,
        family_id=family_id,
        poll_seconds=poll_seconds,
        default_member_id=default_member_id,
        timezone_name=tz_name,
    )


def parse_positive_amount(raw: Any, field_name: str = "amount") -> Decimal:
    """Strictly parse a finite, strictly positive monetary amount using Decimal."""
    if raw is None or isinstance(raw, bool):
        raise ValueError(f"{field_name} is required and must be a positive number")
    cleaned = str(raw).strip().replace("Rp", "").replace("rp", "").replace(" ", "")
    # Support Indonesian thousand separators like '50.000' when no decimal comma/fraction
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", cleaned):
        cleaned = cleaned.replace(".", "")
    else:
        cleaned = cleaned.replace(",", "")
    try:
        val = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid {field_name}: {raw!r}") from exc
    if not val.is_finite() or val <= 0:
        raise ValueError(f"{field_name} must be strictly greater than 0")
    return val.quantize(Decimal("0.01"))


def parse_non_negative_decimal(raw: Any, default: Decimal, field_name: str) -> Decimal:
    """Parse a finite, non-negative decimal (e.g. item price or qty)."""
    if raw is None or raw == "":
        return default
    if isinstance(raw, bool):
        raise ValueError(f"Invalid {field_name}: boolean not allowed")
    cleaned = str(raw).strip().replace("Rp", "").replace("rp", "").replace(" ", "")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", cleaned):
        cleaned = cleaned.replace(".", "")
    else:
        cleaned = cleaned.replace(",", "")
    try:
        val = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid {field_name}: {raw!r}") from exc
    if not val.is_finite() or val < 0:
        raise ValueError(f"{field_name} must be >= 0")
    return val


def normalize_phone_digits(raw: str) -> str:
    """Normalize phone numbers to digits-only E.164 (08xxx -> 628xxx)."""
    digits = re.sub(r"[^\d]", "", str(raw or ""))
    if not digits:
        return ""
    if digits.startswith("0"):
        digits = "62" + digits[1:]
    return digits


def format_idr(amount: Any) -> str:
    """Format numeric value into Rupiah string (e.g. 'Rp 150.000')."""
    try:
        num = Decimal(str(amount or 0))
    except InvalidOperation:
        num = Decimal("0")
    sign = "-" if num < 0 else ""
    whole = abs(num).quantize(Decimal("1"))
    grouped = f"{whole:,}".replace(",", ".")
    return f"{sign}Rp {grouped}"


class SupabaseAPIError(RuntimeError):
    """Sanitized Supabase HTTP error (never leaks API keys or headers)."""

    def __init__(self, status: int, message: str):
        self.status = status
        super().__init__(f"Supabase HTTP {status}: {message}")


def _sanitize_error_body(raw_body: str, secret: str) -> str:
    text = (raw_body or "").strip()
    if secret:
        text = text.replace(secret, "[REDACTED]")
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            msg = parsed.get("message") or parsed.get("error") or parsed.get("hint")
            code = parsed.get("code")
            if msg:
                return f"[{code}] {msg}" if code else str(msg)
    except Exception:
        pass
    return text[:400] if text else "Unknown API error"


class SupabaseRestClient:
    """Minimal HTTPS PostgREST + RPC client scoped to one FamFin family."""

    def __init__(self, config: Optional[FamFinConfig] = None, timeout: float = 20.0):
        self.config = config or load_config()
        self.timeout = timeout

    def _require_config(self) -> FamFinConfig:
        if not self.config.is_configured:
            raise ValueError(
                "FamFin plugin is not configured. Set FAMFIN_SUPABASE_URL (https://...), "
                "FAMFIN_SUPABASE_SERVICE_ROLE_KEY, and FAMFIN_FAMILY_ID (UUID) in Hermes .env."
            )
        return self.config

    def _request_sync(
        self,
        method: str,
        path: str,
        *,
        params: Optional[List[Tuple[str, str]]] = None,
        payload: Any = None,
        prefer: Optional[str] = None,
    ) -> Any:
        cfg = self._require_config()
        url = f"{cfg.supabase_url}{path}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params, safe='(),.*:')}"

        headers = {
            "apikey": cfg.service_role_key,
            "Authorization": f"Bearer {cfg.service_role_key}",
            "Accept": "application/json",
            "User-Agent": "Hermes-FamFin-Plugin/1.0",
        }
        data: Optional[bytes] = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload, default=str).encode("utf-8")
        if prefer:
            headers["Prefer"] = prefer

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                if not raw.strip():
                    return None
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            raise SupabaseAPIError(
                exc.code, _sanitize_error_body(body, cfg.service_role_key)
            ) from None
        except urllib.error.URLError as exc:
            reason = str(getattr(exc, "reason", exc))
            if cfg.service_role_key:
                reason = reason.replace(cfg.service_role_key, "[REDACTED]")
            raise RuntimeError(f"Supabase network error: {reason}") from None

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[List[Tuple[str, str]]] = None,
        payload: Any = None,
        prefer: Optional[str] = None,
    ) -> Any:
        return await asyncio.to_thread(
            self._request_sync,
            method,
            path,
            params=params,
            payload=payload,
            prefer=prefer,
        )

    async def select(
        self,
        table: str,
        *,
        columns: str = "*",
        filters: Optional[List[Tuple[str, str]]] = None,
        order: Optional[str] = None,
        limit: Optional[int] = None,
        scope_family: bool = True,
    ) -> List[Dict[str, Any]]:
        cfg = self._require_config()
        params: List[Tuple[str, str]] = [("select", columns)]
        if scope_family:
            params.append(("family_id", f"eq.{cfg.family_id}"))
        if filters:
            params.extend(filters)
        if order:
            params.append(("order", order))
        if limit is not None:
            params.append(("limit", str(limit)))
        res = await self.request("GET", f"/rest/v1/{table}", params=params)
        return res if isinstance(res, list) else []

    async def insert(
        self, table: str, rows: Any, *, return_representation: bool = True
    ) -> Any:
        prefer = "return=representation" if return_representation else "return=minimal"
        return await self.request(
            "POST", f"/rest/v1/{table}", payload=rows, prefer=prefer
        )

    async def update(
        self,
        table: str,
        values: Dict[str, Any],
        *,
        filters: List[Tuple[str, str]],
        scope_family: bool = True,
    ) -> List[Dict[str, Any]]:
        cfg = self._require_config()
        params: List[Tuple[str, str]] = []
        if scope_family:
            params.append(("family_id", f"eq.{cfg.family_id}"))
        params.extend(filters)
        res = await self.request(
            "PATCH",
            f"/rest/v1/{table}",
            params=params,
            payload=values,
            prefer="return=representation",
        )
        return res if isinstance(res, list) else []

    async def rpc(self, fn_name: str, payload: Optional[Dict[str, Any]] = None) -> Any:
        return await self.request(
            "POST", f"/rest/v1/rpc/{fn_name}", payload=payload or {}
        )
