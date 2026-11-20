"""Two-way Final Finance Family (FamFin) tools for Hermes Agent.

Registers the ``famfin`` toolset via ``ctx.register_tool`` so family members
can query balances/budgets/summaries, record income/expense/transfers, and
manage shopping plans & items directly via WhatsApp chat with Hermes.

Financial & Security Invariants:
- All queries and mutations are hard-scoped to FAMFIN_FAMILY_ID (never LLM-supplied).
- Monetary values are strictly parsed via Decimal and validated (> 0 for transactions).
- Account balances are NEVER modified directly; PostgreSQL triggers
  (000003_balance_transfer_engine.sql) and handle_transfer_transaction RPC own balances.
- Locked shopping plans (status = 'locked') are read-only and refuse item mutations.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import contextvars
import json
import logging
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from .supabase_client import (
    ISO_DATE_RE,
    UUID_RE,
    FamFinConfig,
    SupabaseRestClient,
    format_idr,
    load_config,
    parse_non_negative_decimal,
    parse_positive_amount,
)

logger = logging.getLogger("hermes.plugin.famfin.tools")

TOOLSET = "famfin"


def tool_error(message: str) -> str:
    return json.dumps({"error": str(message)}, ensure_ascii=False)


def _run_async(coro):
    """Run coroutine from a sync Hermes tool handler, preserving ContextVars."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop and loop.is_running():
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(
                contextvars.copy_context().run, asyncio.run, coro
            ).result(timeout=30)
    return asyncio.run(coro)


def _dispatch(coro, log_name: str, fail_msg: str) -> str:
    try:
        result = _run_async(coro)
        return json.dumps({"result": result}, ensure_ascii=False, default=str)
    except Exception as exc:
        logger.error("%s error: %s", log_name, exc)
        return tool_error(f"{fail_msg}: {exc}")


def _check_famfin_available() -> bool:
    return load_config().is_configured


def _validate_iso_date(raw: Optional[str], cfg: FamFinConfig) -> str:
    if not raw or not str(raw).strip():
        return cfg.today_iso()
    cleaned = str(raw).strip()
    if not ISO_DATE_RE.fullmatch(cleaned):
        raise ValueError(f"Invalid date format {cleaned!r}; expected YYYY-MM-DD")
    datetime.strptime(cleaned, "%Y-%m-%d")
    return cleaned


def _parse_int_id(raw: Any, field_name: str, *, required: bool = False) -> Optional[int]:
    if raw is None or raw == "":
        if required:
            raise ValueError(f"Missing required parameter: {field_name}")
        return None
    if isinstance(raw, bool):
        raise ValueError(f"Invalid {field_name}: boolean not allowed")
    try:
        val = int(raw)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"Invalid integer {field_name}: {raw!r}") from exc
    if val <= 0:
        raise ValueError(f"{field_name} must be a positive integer")
    return val


async def _fetch_owned_row(
    client: SupabaseRestClient, table: str, row_id: Any, columns: str = "*"
) -> Optional[Dict[str, Any]]:
    rows = await client.select(
        table, columns=columns, filters=[("id", f"eq.{row_id}")], limit=1
    )
    return rows[0] if rows else None


# ── Async Implementations ────────────────────────────────────────────────────


async def _async_get_overview(
    month: Optional[int] = None,
    year: Optional[int] = None,
    member_id: Optional[int] = None,
    *,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    cfg = rest.config
    today = cfg.today_iso()
    y_default, m_default, _ = (int(p) for p in today.split("-"))

    target_month = m_default if month is None else int(month)
    target_year = y_default if year is None else int(year)
    if not (0 <= target_month <= 12):
        raise ValueError("month must be between 0 (full year) and 12")
    if not (2000 <= target_year <= 2100):
        raise ValueError("year must be between 2000 and 2100")

    summary = await rest.rpc(
        "get_dashboard_summary",
        {
            "p_family_id": cfg.family_id,
            "p_month": target_month,
            "p_year": target_year,
            "p_member_id": member_id,
        },
    )
    accounts = await rest.select(
        "accounts",
        columns="id,name,type,balance,is_active",
        filters=[("is_active", "eq.true")],
        order="name.asc",
    )
    return {
        "period": {"month": target_month, "year": target_year},
        "summary": summary,
        "accounts": [
            {
                "id": a["id"],
                "name": a["name"],
                "type": a["type"],
                "balance": a["balance"],
                "balance_formatted": format_idr(a["balance"]),
            }
            for a in accounts
        ],
    }


async def _async_list_reference_data(
    *, client: Optional[SupabaseRestClient] = None
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    accounts, categories, members = await asyncio.gather(
        rest.select(
            "accounts",
            columns="id,name,type,balance,is_active",
            filters=[("is_active", "eq.true")],
            order="name.asc",
        ),
        rest.select(
            "categories",
            columns="id,name,type",
            order="type.asc,name.asc",
        ),
        rest.select(
            "members",
            columns="id,name,role,whatsapp_number,notifications_enabled,is_active",
            filters=[("is_active", "eq.true")],
            order="name.asc",
        ),
    )
    return {
        "accounts": [
            {
                "id": a["id"],
                "name": a["name"],
                "type": a["type"],
                "balance": a["balance"],
                "balance_formatted": format_idr(a["balance"]),
            }
            for a in accounts
        ],
        "categories": categories,
        "members": members,
    }


async def _async_list_transactions(
    *,
    tx_type: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    category_id: Optional[int] = None,
    account_id: Optional[int] = None,
    member_id: Optional[int] = None,
    search: Optional[str] = None,
    limit: int = 15,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    cfg = rest.config
    clamped_limit = max(1, min(30, int(limit or 15)))
    filters = []
    if tx_type:
        if tx_type not in ("income", "expense", "transfer"):
            raise ValueError("type must be 'income', 'expense', or 'transfer'")
        filters.append(("type", f"eq.{tx_type}"))
    if date_from:
        filters.append(("transaction_date", f"gte.{_validate_iso_date(date_from, cfg)}"))
    if date_to:
        filters.append(("transaction_date", f"lte.{_validate_iso_date(date_to, cfg)}"))
    if category_id is not None:
        filters.append(("category_id", f"eq.{category_id}"))
    if account_id is not None:
        filters.append(("account_id", f"eq.{account_id}"))
    if member_id is not None:
        filters.append(("member_id", f"eq.{member_id}"))
    if search and search.strip():
        safe_q = search.strip().replace("*", "").replace(",", " ")
        filters.append(("description", f"ilike.*{safe_q}*"))

    rows = await rest.select(
        "transactions",
        columns=(
            "id,type,amount,description,transaction_date,"
            "account:accounts(id,name),category:categories(id,name),member:members(id,name)"
        ),
        filters=filters,
        order="transaction_date.desc,id.desc",
        limit=clamped_limit,
    )
    return {
        "count": len(rows),
        "transactions": [
            {
                **r,
                "amount_formatted": format_idr(r.get("amount")),
            }
            for r in rows
        ],
    }


async def _async_check_budget(
    *,
    category_id: int,
    amount: Any = 0,
    date_str: Optional[str] = None,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    cfg = rest.config
    cat = await _fetch_owned_row(rest, "categories", category_id, "id,name,type")
    if not cat:
        raise ValueError(f"Category ID {category_id} not found in this family")
    amt = parse_non_negative_decimal(amount, Decimal("0"), "amount")
    tx_date = _validate_iso_date(date_str, cfg)

    res = await rest.rpc(
        "check_budget_guardrail",
        {
            "p_family_id": cfg.family_id,
            "p_category_id": category_id,
            "p_amount": float(amt),
            "p_date": tx_date,
        },
    )
    return {"category": cat, "date": tx_date, "guardrail": res}


async def _async_add_transaction(
    *,
    tx_type: str,
    amount: Any,
    account_id: int,
    category_id: int,
    description: str,
    member_id: Optional[int] = None,
    transaction_date: Optional[str] = None,
    notify_group_on_over_budget: bool = True,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    cfg = rest.config

    tx_type = str(tx_type or "").strip().lower()
    if tx_type not in ("income", "expense"):
        raise ValueError("type must be 'income' or 'expense' (use famfin_transfer for transfers)")

    amt = parse_positive_amount(amount, "amount")
    tx_date = _validate_iso_date(transaction_date, cfg)
    desc = str(description or "").strip()[:255]
    if not desc:
        raise ValueError("description is required")

    account = await _fetch_owned_row(rest, "accounts", account_id, "id,name,type,balance,is_active")
    if not account:
        raise ValueError(f"Account ID {account_id} not found in this family")
    if not account.get("is_active", True):
        raise ValueError(f"Account '{account['name']}' is inactive")

    category = await _fetch_owned_row(rest, "categories", category_id, "id,name,type")
    if not category:
        raise ValueError(f"Category ID {category_id} not found in this family")
    if category.get("type") != tx_type:
        raise ValueError(
            f"Category '{category['name']}' has type '{category.get('type')}', "
            f"which does not match transaction type '{tx_type}'"
        )

    effective_member_id = member_id if member_id is not None else cfg.default_member_id
    member_name = "Family"
    if effective_member_id is not None:
        member = await _fetch_owned_row(rest, "members", effective_member_id, "id,name,is_active")
        if not member:
            raise ValueError(f"Member ID {effective_member_id} not found in this family")
        member_name = member["name"]

    guardrail = None
    if tx_type == "expense":
        guardrail = await rest.rpc(
            "check_budget_guardrail",
            {
                "p_family_id": cfg.family_id,
                "p_category_id": category_id,
                "p_amount": float(amt),
                "p_date": tx_date,
            },
        )

    # Insert transaction — PostgreSQL trigger on_transaction_changed atomically updates account balance.
    inserted = await rest.insert(
        "transactions",
        [
            {
                "family_id": cfg.family_id,
                "member_id": effective_member_id,
                "account_id": account_id,
                "category_id": category_id,
                "type": tx_type,
                "amount": str(amt),
                "description": desc,
                "transaction_date": tx_date,
            }
        ],
    )
    tx_row = inserted[0] if isinstance(inserted, list) and inserted else inserted

    updated_account = await _fetch_owned_row(rest, "accounts", account_id, "id,name,balance")

    # Optionally enqueue budget alert into whatsapp_outbox if budget was exceeded
    budget_alert_queued = False
    if (
        notify_group_on_over_budget
        and isinstance(guardrail, dict)
        and guardrail.get("exceeded") is True
    ):
        fam_rows = await rest.select(
            "families",
            columns="id,whatsapp_group_id",
            filters=[("id", f"eq.{cfg.family_id}")],
            scope_family=False,
            limit=1,
        )
        group_id = (fam_rows[0].get("whatsapp_group_id") or "").strip() if fam_rows else ""
        if group_id:
            limit_amt = Decimal(str(guardrail.get("budget_amount") or 0))
            projected = Decimal(str(guardrail.get("projected_spent") or 0))
            pct = int(round((projected / limit_amt) * 100)) if limit_amt > 0 else 100
            alert_msg = (
                "🚨 *PERINGATAN ANGGARAN* 🚨\n"
                "*========================*\n\n"
                f"Halo Keluarga! 👋\n{member_name} baru saja mencatat transaksi lewat WhatsApp "
                f"yang membuat kategori *{category['name']}* melebihi anggaran!\n\n"
                f"💸 *Ditambahkan:* {format_idr(amt)}\n"
                f"📊 *Total Terpakai:* {format_idr(projected)}\n"
                f"⛔ *Batas Bulanan:* {format_idr(limit_amt)}\n\n"
                f"*⚠️ Pemakaian anggaran saat ini mencapai {pct}%!*"
            )
            try:
                await rest.insert(
                    "whatsapp_outbox",
                    [
                        {
                            "family_id": cfg.family_id,
                            "event_type": "budget_alert",
                            "target_type": "group",
                            "target_group_id": group_id,
                            "message": alert_msg,
                            "status": "pending",
                            "attempts": 0,
                        }
                    ],
                    return_representation=False,
                )
                budget_alert_queued = True
            except Exception as exc:
                logger.warning("famfin_add_transaction: failed to queue budget alert: %s", exc)

    return {
        "transaction": tx_row,
        "amount_formatted": format_idr(amt),
        "account": {
            "id": account["id"],
            "name": account["name"],
            "previous_balance": account["balance"],
            "new_balance": updated_account["balance"] if updated_account else None,
            "new_balance_formatted": format_idr(
                updated_account["balance"] if updated_account else 0
            ),
        },
        "category": category,
        "member_name": member_name,
        "budget_guardrail": guardrail,
        "budget_alert_queued": budget_alert_queued,
    }


async def _async_transfer(
    *,
    from_account_id: int,
    to_account_id: int,
    amount: Any,
    description: str = "Transfer",
    member_id: Optional[int] = None,
    transaction_date: Optional[str] = None,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    cfg = rest.config

    if from_account_id == to_account_id:
        raise ValueError("from_account_id and to_account_id must be different")
    amt = parse_positive_amount(amount, "amount")
    tx_date = _validate_iso_date(transaction_date, cfg)
    desc = (str(description or "Transfer").strip() or "Transfer")[:255]

    src = await _fetch_owned_row(rest, "accounts", from_account_id, "id,name,balance,is_active")
    dst = await _fetch_owned_row(rest, "accounts", to_account_id, "id,name,balance,is_active")
    if not src:
        raise ValueError(f"Source account ID {from_account_id} not found in this family")
    if not dst:
        raise ValueError(f"Destination account ID {to_account_id} not found in this family")

    effective_member_id = member_id if member_id is not None else cfg.default_member_id
    if effective_member_id is not None:
        member = await _fetch_owned_row(rest, "members", effective_member_id, "id,name")
        if not member:
            raise ValueError(f"Member ID {effective_member_id} not found in this family")

    # Atomic dual-leg transfer handled by PostgreSQL RPC
    await rest.rpc(
        "handle_transfer_transaction",
        {
            "p_family_id": cfg.family_id,
            "p_member_id": effective_member_id,
            "p_from_account_id": from_account_id,
            "p_to_account_id": to_account_id,
            "p_amount": float(amt),
            "p_date": tx_date,
            "p_description": desc,
        },
    )

    new_src, new_dst = await asyncio.gather(
        _fetch_owned_row(rest, "accounts", from_account_id, "id,name,balance"),
        _fetch_owned_row(rest, "accounts", to_account_id, "id,name,balance"),
    )
    return {
        "success": True,
        "amount": str(amt),
        "amount_formatted": format_idr(amt),
        "date": tx_date,
        "description": desc,
        "from_account": {
            "id": src["id"],
            "name": src["name"],
            "new_balance": new_src["balance"] if new_src else None,
            "new_balance_formatted": format_idr(new_src["balance"] if new_src else 0),
        },
        "to_account": {
            "id": dst["id"],
            "name": dst["name"],
            "new_balance": new_dst["balance"] if new_dst else None,
            "new_balance_formatted": format_idr(new_dst["balance"] if new_dst else 0),
        },
    }


async def _async_list_shopping_plans(
    *,
    status: Optional[str] = "progress",
    limit: int = 10,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    clamped_limit = max(1, min(25, int(limit or 10)))
    filters = []
    if status and status != "all":
        if status not in ("progress", "done", "locked"):
            raise ValueError("status must be 'progress', 'done', 'locked', or 'all'")
        filters.append(("status", f"eq.{status}"))

    plans = await rest.select(
        "shopping_plans",
        columns=(
            "id,location,status,created_at,updated_at,"
            "created_by_member:members!created_by(id,name),"
            "shopping_items(id,name,qty,unit,price,is_checked)"
        ),
        filters=filters,
        order="created_at.desc",
        limit=clamped_limit,
    )
    formatted = []
    for plan in plans:
        items = plan.get("shopping_items") or []
        total = sum((Decimal(str(it.get("price") or 0)) for it in items), Decimal("0"))
        checked = sum(1 for it in items if it.get("is_checked"))
        formatted.append(
            {
                "id": plan["id"],
                "location": plan["location"],
                "status": plan["status"],
                "created_at": plan.get("created_at"),
                "created_by": plan.get("created_by_member"),
                "item_count": len(items),
                "checked_count": checked,
                "estimated_total": str(total),
                "estimated_total_formatted": format_idr(total),
                "items": items,
            }
        )
    return {"count": len(formatted), "plans": formatted}


def _normalize_shopping_item_rows(
    plan_id: str, items: List[Dict[str, Any]], added_by: Optional[int]
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"items[{idx}] must be an object with at least 'name'")
        name = str(item.get("name") or "").strip()[:255]
        if not name:
            raise ValueError(f"items[{idx}].name is required")
        qty = parse_non_negative_decimal(item.get("qty"), Decimal("1"), f"items[{idx}].qty")
        if qty <= 0:
            qty = Decimal("1")
        unit = (str(item.get("unit") or "pcs").strip() or "pcs")[:50]
        price = parse_non_negative_decimal(item.get("price"), Decimal("0"), f"items[{idx}].price")
        rows.append(
            {
                "shopping_plan_id": plan_id,
                "name": name,
                "qty": float(qty),
                "unit": unit,
                "price": str(price.quantize(Decimal("0.01"))),
                "added_by": added_by,
                "is_checked": bool(item.get("is_checked", False)),
            }
        )
    return rows


async def _async_create_shopping_plan(
    *,
    location: str,
    created_by: Optional[int] = None,
    items: Optional[List[Dict[str, Any]]] = None,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    cfg = rest.config

    loc = str(location or "").strip()[:255]
    if not loc:
        raise ValueError("location is required (e.g. 'Superindo', 'Pasar Pagi')")

    effective_member = created_by if created_by is not None else cfg.default_member_id
    if effective_member is not None:
        member = await _fetch_owned_row(rest, "members", effective_member, "id,name")
        if not member:
            raise ValueError(f"Member ID {effective_member} not found in this family")

    created = await rest.insert(
        "shopping_plans",
        [
            {
                "family_id": cfg.family_id,
                "location": loc,
                "created_by": effective_member,
                "status": "progress",
                "assigned_members": [],
            }
        ],
    )
    plan = created[0] if isinstance(created, list) and created else created

    inserted_items: List[Dict[str, Any]] = []
    if items:
        item_rows = _normalize_shopping_item_rows(plan["id"], items, effective_member)
        res_items = await rest.insert("shopping_items", item_rows)
        inserted_items = res_items if isinstance(res_items, list) else []

    return {"plan": plan, "items": inserted_items}


async def _async_add_shopping_items(
    *,
    plan_id: str,
    items: List[Dict[str, Any]],
    added_by: Optional[int] = None,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    cfg = rest.config

    if not UUID_RE.fullmatch(str(plan_id or "").strip()):
        raise ValueError("plan_id must be a valid UUID")
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a non-empty list")

    plan = await _fetch_owned_row(rest, "shopping_plans", plan_id, "id,location,status")
    if not plan:
        raise ValueError(f"Shopping plan {plan_id} not found in this family")
    if plan.get("status") == "locked":
        raise ValueError(f"Shopping plan '{plan['location']}' is locked and cannot be modified")

    effective_member = added_by if added_by is not None else cfg.default_member_id
    item_rows = _normalize_shopping_item_rows(plan["id"], items, effective_member)
    inserted = await rest.insert("shopping_items", item_rows)
    return {
        "plan": plan,
        "added_items": inserted if isinstance(inserted, list) else [],
    }


async def _async_update_shopping_item(
    *,
    item_id: str,
    is_checked: Optional[bool] = None,
    price: Any = None,
    qty: Any = None,
    unit: Optional[str] = None,
    name: Optional[str] = None,
    client: Optional[SupabaseRestClient] = None,
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    if not UUID_RE.fullmatch(str(item_id or "").strip()):
        raise ValueError("item_id must be a valid UUID")

    # Fetch item and verify parent shopping_plan belongs to our family and is not locked
    items = await rest.select(
        "shopping_items",
        columns="id,shopping_plan_id,name,qty,unit,price,is_checked",
        filters=[("id", f"eq.{item_id}")],
        scope_family=False,
        limit=1,
    )
    if not items:
        raise ValueError(f"Shopping item {item_id} not found")
    item = items[0]

    plan = await _fetch_owned_row(
        rest, "shopping_plans", item["shopping_plan_id"], "id,location,status"
    )
    if not plan:
        raise ValueError("Shopping item does not belong to this family")
    if plan.get("status") == "locked":
        raise ValueError(f"Shopping plan '{plan['location']}' is locked and cannot be modified")

    patch: Dict[str, Any] = {}
    if is_checked is not None:
        patch["is_checked"] = bool(is_checked)
    if price is not None:
        dec_price = parse_non_negative_decimal(price, Decimal("0"), "price")
        patch["price"] = str(dec_price.quantize(Decimal("0.01")))
    if qty is not None:
        dec_qty = parse_non_negative_decimal(qty, Decimal("1"), "qty")
        if dec_qty <= 0:
            raise ValueError("qty must be > 0")
        patch["qty"] = float(dec_qty)
    if unit is not None and str(unit).strip():
        patch["unit"] = str(unit).strip()[:50]
    if name is not None and str(name).strip():
        patch["name"] = str(name).strip()[:255]

    if not patch:
        raise ValueError("Provide at least one field to update (is_checked, price, qty, unit, or name)")

    updated = await rest.update(
        "shopping_items",
        patch,
        filters=[("id", f"eq.{item_id}")],
        scope_family=False,
    )
    return {
        "plan": plan,
        "item": updated[0] if updated else item,
    }


async def _async_outbox_status(
    *, limit: int = 10, client: Optional[SupabaseRestClient] = None
) -> Dict[str, Any]:
    rest = client or SupabaseRestClient()
    clamped = max(1, min(25, int(limit or 10)))
    rows = await rest.select(
        "whatsapp_outbox",
        columns="id,event_type,target_type,target_group_id,status,attempts,last_error,sent_at,created_at,expires_at",
        order="created_at.desc",
        limit=clamped,
    )
    return {"count": len(rows), "entries": rows}


# ── Tool Schemas ─────────────────────────────────────────────────────────────

FAMFIN_GET_OVERVIEW_SCHEMA = {
    "name": "famfin_get_overview",
    "description": (
        "Get the family's financial overview for a given month and year: total balance, "
        "active account balances, monthly income, monthly expense, net savings, "
        "budget utilization per category, and category/member breakdown."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "month": {
                "type": "integer",
                "description": "Month 1-12 (or 0 for full year). Omit for current month.",
            },
            "year": {
                "type": "integer",
                "description": "4-digit year (e.g. 2026). Omit for current year.",
            },
            "member_id": {
                "type": "integer",
                "description": "Optional family member ID to filter income/expense.",
            },
        },
        "required": [],
    },
}

FAMFIN_LIST_REFERENCE_DATA_SCHEMA = {
    "name": "famfin_list_reference_data",
    "description": (
        "List all active family accounts (wallets/banks with balances), categories "
        "(income/expense), and family members. ALWAYS call this first when you need "
        "valid account_id, category_id, or member_id before creating transactions."
    ),
    "parameters": {"type": "object", "properties": {}, "required": []},
}

FAMFIN_LIST_TRANSACTIONS_SCHEMA = {
    "name": "famfin_list_transactions",
    "description": "List recent family financial transactions with optional filters.",
    "parameters": {
        "type": "object",
        "properties": {
            "type": {"type": "string", "enum": ["income", "expense", "transfer"]},
            "date_from": {"type": "string", "description": "Start date YYYY-MM-DD"},
            "date_to": {"type": "string", "description": "End date YYYY-MM-DD"},
            "category_id": {"type": "integer"},
            "account_id": {"type": "integer"},
            "member_id": {"type": "integer"},
            "search": {"type": "string", "description": "Substring match on description"},
            "limit": {"type": "integer", "description": "Max rows (1-30, default 15)"},
        },
        "required": [],
    },
}

FAMFIN_CHECK_BUDGET_SCHEMA = {
    "name": "famfin_check_budget",
    "description": (
        "Check monthly budget utilization and over-budget projection for a category "
        "using the authoritative check_budget_guardrail RPC."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "category_id": {"type": "integer", "description": "Expense category ID"},
            "amount": {"type": "number", "description": "Optional prospective expense amount in IDR (default 0)"},
            "date": {"type": "string", "description": "Date YYYY-MM-DD (defaults to today WIB)"},
        },
        "required": ["category_id"],
    },
}

FAMFIN_ADD_TRANSACTION_SCHEMA = {
    "name": "famfin_add_transaction",
    "description": (
        "Record a new family income or expense transaction in FamFin. "
        "Account balance is updated atomically by PostgreSQL triggers. "
        "For expense transactions, budget guardrail is checked automatically."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "type": {"type": "string", "enum": ["income", "expense"]},
            "amount": {"type": "number", "description": "Strictly positive amount in IDR (e.g. 50000)"},
            "account_id": {"type": "integer", "description": "Valid active account ID from famfin_list_reference_data"},
            "category_id": {"type": "integer", "description": "Valid category ID matching type"},
            "description": {"type": "string", "description": "Short transaction description"},
            "member_id": {"type": "integer", "description": "Optional family member ID"},
            "transaction_date": {"type": "string", "description": "YYYY-MM-DD (defaults to today WIB)"},
            "notify_group_on_over_budget": {
                "type": "boolean",
                "description": "Queue Family Group WhatsApp budget alert if exceeded (default true)",
            },
        },
        "required": ["type", "amount", "account_id", "category_id", "description"],
    },
}

FAMFIN_TRANSFER_SCHEMA = {
    "name": "famfin_transfer",
    "description": "Atomically transfer funds between two family accounts (e.g. Bank to E-Wallet).",
    "parameters": {
        "type": "object",
        "properties": {
            "from_account_id": {"type": "integer", "description": "Source account ID"},
            "to_account_id": {"type": "integer", "description": "Destination account ID"},
            "amount": {"type": "number", "description": "Strictly positive transfer amount in IDR"},
            "description": {"type": "string", "description": "Transfer note (default 'Transfer')"},
            "member_id": {"type": "integer", "description": "Optional family member ID"},
            "transaction_date": {"type": "string", "description": "YYYY-MM-DD (defaults to today WIB)"},
        },
        "required": ["from_account_id", "to_account_id", "amount"],
    },
}

FAMFIN_LIST_SHOPPING_PLANS_SCHEMA = {
    "name": "famfin_list_shopping_plans",
    "description": "List collaborative family shopping plans and their items (with qty, unit, price, checked status).",
    "parameters": {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": ["progress", "done", "locked", "all"],
                "description": "Filter by status (default 'progress')",
            },
            "limit": {"type": "integer", "description": "Max plans (1-25, default 10)"},
        },
        "required": [],
    },
}

FAMFIN_CREATE_SHOPPING_PLAN_SCHEMA = {
    "name": "famfin_create_shopping_plan",
    "description": "Create a new family shopping plan (e.g. 'Superindo') with optional initial items.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "Store or market name"},
            "created_by": {"type": "integer", "description": "Optional member ID"},
            "items": {
                "type": "array",
                "description": "Optional list of items to add immediately",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "qty": {"type": "number"},
                        "unit": {"type": "string"},
                        "price": {"type": "number"},
                    },
                    "required": ["name"],
                },
            },
        },
        "required": ["location"],
    },
}

FAMFIN_ADD_SHOPPING_ITEMS_SCHEMA = {
    "name": "famfin_add_shopping_items",
    "description": "Add one or more items to an existing unlocked shopping plan.",
    "parameters": {
        "type": "object",
        "properties": {
            "plan_id": {"type": "string", "description": "Shopping plan UUID"},
            "added_by": {"type": "integer", "description": "Optional member ID"},
            "items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "qty": {"type": "number"},
                        "unit": {"type": "string"},
                        "price": {"type": "number"},
                    },
                    "required": ["name"],
                },
            },
        },
        "required": ["plan_id", "items"],
    },
}

FAMFIN_UPDATE_SHOPPING_ITEM_SCHEMA = {
    "name": "famfin_update_shopping_item",
    "description": "Check/uncheck a shopping item or update its price, qty, unit, or name on an unlocked plan.",
    "parameters": {
        "type": "object",
        "properties": {
            "item_id": {"type": "string", "description": "Shopping item UUID"},
            "is_checked": {"type": "boolean"},
            "price": {"type": "number"},
            "qty": {"type": "number"},
            "unit": {"type": "string"},
            "name": {"type": "string"},
        },
        "required": ["item_id"],
    },
}

FAMFIN_OUTBOX_STATUS_SCHEMA = {
    "name": "famfin_outbox_status",
    "description": "Inspect recent WhatsApp notification queue entries (pending, sent, failed, expired).",
    "parameters": {
        "type": "object",
        "properties": {
            "limit": {"type": "integer", "description": "Max entries (1-25, default 10)"},
        },
        "required": [],
    },
}


# ── Sync Handlers ────────────────────────────────────────────────────────────


def _handle_get_overview(args: dict, **kw) -> str:
    return _dispatch(
        _async_get_overview(
            month=args.get("month"),
            year=args.get("year"),
            member_id=_parse_int_id(args.get("member_id"), "member_id"),
        ),
        "famfin_get_overview",
        "Failed to load FamFin overview",
    )


def _handle_list_reference_data(args: dict, **kw) -> str:
    return _dispatch(
        _async_list_reference_data(),
        "famfin_list_reference_data",
        "Failed to list FamFin reference data",
    )


def _handle_list_transactions(args: dict, **kw) -> str:
    return _dispatch(
        _async_list_transactions(
            tx_type=args.get("type"),
            date_from=args.get("date_from"),
            date_to=args.get("date_to"),
            category_id=_parse_int_id(args.get("category_id"), "category_id"),
            account_id=_parse_int_id(args.get("account_id"), "account_id"),
            member_id=_parse_int_id(args.get("member_id"), "member_id"),
            search=args.get("search"),
            limit=args.get("limit", 15),
        ),
        "famfin_list_transactions",
        "Failed to list FamFin transactions",
    )


def _handle_check_budget(args: dict, **kw) -> str:
    try:
        cat_id = _parse_int_id(args.get("category_id"), "category_id", required=True)
    except ValueError as exc:
        return tool_error(str(exc))
    return _dispatch(
        _async_check_budget(
            category_id=cat_id,
            amount=args.get("amount", 0),
            date_str=args.get("date"),
        ),
        "famfin_check_budget",
        "Failed to check budget",
    )


def _handle_add_transaction(args: dict, **kw) -> str:
    try:
        acc_id = _parse_int_id(args.get("account_id"), "account_id", required=True)
        cat_id = _parse_int_id(args.get("category_id"), "category_id", required=True)
        mem_id = _parse_int_id(args.get("member_id"), "member_id")
    except ValueError as exc:
        return tool_error(str(exc))
    return _dispatch(
        _async_add_transaction(
            tx_type=args.get("type", ""),
            amount=args.get("amount"),
            account_id=acc_id,
            category_id=cat_id,
            description=args.get("description", ""),
            member_id=mem_id,
            transaction_date=args.get("transaction_date"),
            notify_group_on_over_budget=bool(args.get("notify_group_on_over_budget", True)),
        ),
        "famfin_add_transaction",
        "Failed to record transaction",
    )


def _handle_transfer(args: dict, **kw) -> str:
    try:
        from_id = _parse_int_id(args.get("from_account_id"), "from_account_id", required=True)
        to_id = _parse_int_id(args.get("to_account_id"), "to_account_id", required=True)
        mem_id = _parse_int_id(args.get("member_id"), "member_id")
    except ValueError as exc:
        return tool_error(str(exc))
    return _dispatch(
        _async_transfer(
            from_account_id=from_id,
            to_account_id=to_id,
            amount=args.get("amount"),
            description=args.get("description", "Transfer"),
            member_id=mem_id,
            transaction_date=args.get("transaction_date"),
        ),
        "famfin_transfer",
        "Failed to transfer funds",
    )


def _handle_list_shopping_plans(args: dict, **kw) -> str:
    return _dispatch(
        _async_list_shopping_plans(
            status=args.get("status", "progress"),
            limit=args.get("limit", 10),
        ),
        "famfin_list_shopping_plans",
        "Failed to list shopping plans",
    )


def _handle_create_shopping_plan(args: dict, **kw) -> str:
    try:
        mem_id = _parse_int_id(args.get("created_by"), "created_by")
    except ValueError as exc:
        return tool_error(str(exc))
    return _dispatch(
        _async_create_shopping_plan(
            location=args.get("location", ""),
            created_by=mem_id,
            items=args.get("items"),
        ),
        "famfin_create_shopping_plan",
        "Failed to create shopping plan",
    )


def _handle_add_shopping_items(args: dict, **kw) -> str:
    try:
        mem_id = _parse_int_id(args.get("added_by"), "added_by")
    except ValueError as exc:
        return tool_error(str(exc))
    return _dispatch(
        _async_add_shopping_items(
            plan_id=args.get("plan_id", ""),
            items=args.get("items") or [],
            added_by=mem_id,
        ),
        "famfin_add_shopping_items",
        "Failed to add shopping items",
    )


def _handle_update_shopping_item(args: dict, **kw) -> str:
    return _dispatch(
        _async_update_shopping_item(
            item_id=args.get("item_id", ""),
            is_checked=args.get("is_checked"),
            price=args.get("price"),
            qty=args.get("qty"),
            unit=args.get("unit"),
            name=args.get("name"),
        ),
        "famfin_update_shopping_item",
        "Failed to update shopping item",
    )


def _handle_outbox_status(args: dict, **kw) -> str:
    return _dispatch(
        _async_outbox_status(limit=args.get("limit", 10)),
        "famfin_outbox_status",
        "Failed to inspect WhatsApp outbox",
    )


TOOLS = (
    (FAMFIN_GET_OVERVIEW_SCHEMA, _handle_get_overview),
    (FAMFIN_LIST_REFERENCE_DATA_SCHEMA, _handle_list_reference_data),
    (FAMFIN_LIST_TRANSACTIONS_SCHEMA, _handle_list_transactions),
    (FAMFIN_CHECK_BUDGET_SCHEMA, _handle_check_budget),
    (FAMFIN_ADD_TRANSACTION_SCHEMA, _handle_add_transaction),
    (FAMFIN_TRANSFER_SCHEMA, _handle_transfer),
    (FAMFIN_LIST_SHOPPING_PLANS_SCHEMA, _handle_list_shopping_plans),
    (FAMFIN_CREATE_SHOPPING_PLAN_SCHEMA, _handle_create_shopping_plan),
    (FAMFIN_ADD_SHOPPING_ITEMS_SCHEMA, _handle_add_shopping_items),
    (FAMFIN_UPDATE_SHOPPING_ITEM_SCHEMA, _handle_update_shopping_item),
    (FAMFIN_OUTBOX_STATUS_SCHEMA, _handle_outbox_status),
)


def register_tools(ctx) -> None:
    """Register all FamFin 2-way tools under the ``famfin`` toolset."""
    for schema, handler in TOOLS:
        ctx.register_tool(
            name=schema["name"],
            toolset=TOOLSET,
            schema=schema,
            handler=handler,
            check_fn=_check_famfin_available,
            emoji="💰",
        )
