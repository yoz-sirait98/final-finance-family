"""Unit tests for the FamFin Hermes plugin (money integrity, security, tools, outbox worker)."""

from __future__ import annotations

import asyncio
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Ensure hermes/plugins is importable as package root
PLUGINS_ROOT = Path(__file__).resolve().parents[2]
if str(PLUGINS_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGINS_ROOT))

from famfin import register
from famfin.outbox_worker import process_outbox_once
from famfin.supabase_client import (
    FamFinConfig,
    _sanitize_error_body,
    format_idr,
    normalize_phone_digits,
    parse_positive_amount,
)
from famfin.tools import (
    TOOLS,
    _async_add_shopping_items,
    _async_add_transaction,
    _async_create_shopping_plan,
    _async_transfer,
    _async_update_shopping_item,
)

TEST_FAMILY_ID = "11111111-2222-3333-4444-555555555555"
TEST_PLAN_ID = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
TEST_ITEM_ID = "99999999-8888-7777-6666-555555555555"


class FakeSupabaseClient:
    """In-memory mock of SupabaseRestClient for deterministic verification."""

    def __init__(self, *, tables: Optional[Dict[str, List[Dict[str, Any]]]] = None, rpcs=None):
        self.config = FamFinConfig(
            supabase_url="https://example.supabase.co",
            service_role_key="secret-service-role-key-do-not-leak",
            family_id=TEST_FAMILY_ID,
            poll_seconds=5.0,
            default_member_id=1,
            timezone_name="Asia/Jakarta",
        )
        self.tables: Dict[str, List[Dict[str, Any]]] = tables or {}
        self.rpcs: Dict[str, Any] = rpcs or {}
        self.inserts: List[Tuple[str, Any]] = []
        self.updates: List[Tuple[str, Dict[str, Any], List[Tuple[str, str]]]] = []
        self.rpc_calls: List[Tuple[str, Dict[str, Any]]] = []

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
        rows = list(self.tables.get(table, []))
        if scope_family:
            rows = [r for r in rows if r.get("family_id", TEST_FAMILY_ID) == self.config.family_id]
        for col, expr in filters or []:
            if expr.startswith("eq."):
                val = expr[3:]
                rows = [r for r in rows if str(r.get(col)) == val]
        if limit is not None:
            rows = rows[:limit]
        return rows

    async def insert(self, table: str, rows: Any, *, return_representation: bool = True) -> Any:
        self.inserts.append((table, rows))
        if isinstance(rows, list):
            created = []
            for idx, r in enumerate(rows, start=1):
                item = dict(r)
                item.setdefault("id", TEST_PLAN_ID if table == "shopping_plans" else idx)
                created.append(item)
            self.tables.setdefault(table, []).extend(created)
            return created
        return rows

    async def update(
        self,
        table: str,
        values: Dict[str, Any],
        *,
        filters: List[Tuple[str, str]],
        scope_family: bool = True,
    ) -> List[Dict[str, Any]]:
        self.updates.append((table, values, filters))
        rows = await self.select(table, filters=filters, scope_family=scope_family)
        for r in rows:
            r.update(values)
        return rows

    async def rpc(self, fn_name: str, payload: Optional[Dict[str, Any]] = None) -> Any:
        self.rpc_calls.append((fn_name, payload or {}))
        handler = self.rpcs.get(fn_name)
        if callable(handler):
            return handler(payload or {})
        return handler


class TestMoneyAndSanitization(unittest.TestCase):
    def test_parse_positive_amount(self):
        self.assertEqual(parse_positive_amount(50000), Decimal("50000.00"))
        self.assertEqual(parse_positive_amount("Rp 150.000"), Decimal("150000.00"))
        self.assertEqual(parse_positive_amount("25000.5"), Decimal("25000.50"))
        for bad in (0, -100, "-50", "abc", "", None, True, False, "NaN"):
            with self.assertRaises(ValueError):
                parse_positive_amount(bad)

    def test_phone_normalization(self):
        self.assertEqual(normalize_phone_digits("0812-3456-7890"), "6281234567890")
        self.assertEqual(normalize_phone_digits("+62 813 9999 0000"), "6281399990000")
        self.assertEqual(normalize_phone_digits(""), "")

    def test_format_idr(self):
        self.assertEqual(format_idr(150000), "Rp 150.000")
        self.assertEqual(format_idr(-25000), "-Rp 25.000")

    def test_sanitize_error_body_redacts_secret(self):
        secret = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.supersecret"
        sanitized = _sanitize_error_body(f"Auth failed for token {secret}", secret)
        self.assertNotIn(secret, sanitized)
        self.assertIn("[REDACTED]", sanitized)


class TestFamFinTools(unittest.TestCase):
    def _base_tables(self) -> Dict[str, List[Dict[str, Any]]]:
        return {
            "families": [{"id": TEST_FAMILY_ID, "whatsapp_group_id": "120363000111@g.us"}],
            "accounts": [
                {"id": 10, "family_id": TEST_FAMILY_ID, "name": "Bank BCA", "type": "bank", "balance": 1000000, "is_active": True},
                {"id": 11, "family_id": TEST_FAMILY_ID, "name": "GoPay", "type": "ewallet", "balance": 200000, "is_active": True},
                {"id": 99, "family_id": "99999999-9999-9999-9999-999999999999", "name": "Other Family", "type": "bank", "balance": 500000, "is_active": True},
            ],
            "categories": [
                {"id": 20, "family_id": TEST_FAMILY_ID, "name": "Groceries", "type": "expense"},
                {"id": 21, "family_id": TEST_FAMILY_ID, "name": "Salary", "type": "income"},
            ],
            "members": [
                {"id": 1, "family_id": TEST_FAMILY_ID, "name": "Yosua", "role": "father", "is_active": True},
            ],
            "shopping_plans": [
                {"id": TEST_PLAN_ID, "family_id": TEST_FAMILY_ID, "location": "Superindo", "status": "progress"},
                {"id": "bbbbbbbb-bbbb-cccc-dddd-eeeeeeeeeeee", "family_id": TEST_FAMILY_ID, "location": "Old Locked", "status": "locked"},
            ],
            "shopping_items": [
                {"id": TEST_ITEM_ID, "shopping_plan_id": TEST_PLAN_ID, "name": "Susu", "qty": 2, "unit": "liter", "price": 35000, "is_checked": False},
            ],
        }

    def test_add_expense_triggers_over_budget_outbox_alert(self):
        client = FakeSupabaseClient(
            tables=self._base_tables(),
            rpcs={
                "check_budget_guardrail": {
                    "allowed": True,
                    "exceeded": True,
                    "budget_amount": 500000,
                    "current_spent": 480000,
                    "projected_spent": 530000,
                }
            },
        )
        res = asyncio.run(
            _async_add_transaction(
                tx_type="expense",
                amount="50.000",
                account_id=10,
                category_id=20,
                description="Beli buah",
                client=client,
            )
        )
        self.assertTrue(res["budget_alert_queued"])
        inserted_tables = [t for t, _ in client.inserts]
        self.assertEqual(inserted_tables, ["transactions", "whatsapp_outbox"])
        # Balance must NEVER be manually patched via UPDATE accounts
        self.assertEqual(client.updates, [])

    def test_add_transaction_blocks_cross_family_account(self):
        client = FakeSupabaseClient(tables=self._base_tables())
        with self.assertRaises(ValueError):
            asyncio.run(
                _async_add_transaction(
                    tx_type="expense",
                    amount=10000,
                    account_id=99,  # belongs to another family
                    category_id=20,
                    description="Should fail",
                    client=client,
                )
            )

    def test_add_transaction_blocks_category_type_mismatch(self):
        client = FakeSupabaseClient(tables=self._base_tables())
        with self.assertRaises(ValueError):
            asyncio.run(
                _async_add_transaction(
                    tx_type="expense",
                    amount=10000,
                    account_id=10,
                    category_id=21,  # income category
                    description="Mismatch",
                    client=client,
                )
            )

    def test_transfer_uses_atomic_rpc(self):
        client = FakeSupabaseClient(tables=self._base_tables())
        res = asyncio.run(
            _async_transfer(
                from_account_id=10,
                to_account_id=11,
                amount=250000,
                description="Top up GoPay",
                client=client,
            )
        )
        self.assertTrue(res["success"])
        self.assertEqual(client.rpc_calls[0][0], "handle_transfer_transaction")
        self.assertEqual(client.rpc_calls[0][1]["p_amount"], 250000.0)

    def test_transfer_rejects_same_account(self):
        client = FakeSupabaseClient(tables=self._base_tables())
        with self.assertRaises(ValueError):
            asyncio.run(
                _async_transfer(from_account_id=10, to_account_id=10, amount=10000, client=client)
            )

    def test_shopping_locked_plan_is_read_only(self):
        client = FakeSupabaseClient(tables=self._base_tables())
        with self.assertRaises(ValueError):
            asyncio.run(
                _async_add_shopping_items(
                    plan_id="bbbbbbbb-bbbb-cccc-dddd-eeeeeeeeeeee",
                    items=[{"name": "Telur", "qty": 1, "unit": "kg"}],
                    client=client,
                )
            )

    def test_shopping_create_and_update_item(self):
        client = FakeSupabaseClient(tables=self._base_tables())
        created = asyncio.run(
            _async_create_shopping_plan(
                location="Pasar Pagi",
                items=[{"name": "Tomat", "qty": 1, "unit": "kg", "price": 20000}],
                client=client,
            )
        )
        self.assertEqual(created["plan"]["location"], "Pasar Pagi")
        self.assertEqual(len(created["items"]), 1)

        updated = asyncio.run(
            _async_update_shopping_item(
                item_id=TEST_ITEM_ID, is_checked=True, price=38000, client=client
            )
        )
        self.assertTrue(updated["item"]["is_checked"])
        self.assertEqual(updated["item"]["price"], "38000.00")


class TestOutboxWorker(unittest.TestCase):
    def test_outbox_delivers_group_and_numbers_and_handles_failure(self):
        claimed_rows = [
            {
                "id": "out-1",
                "event_type": "shopping_checkout",
                "target_type": "group",
                "target_group_id": "120363000111@g.us",
                "target_numbers": [],
                "message": "Struk belanja selesai",
            },
            {
                "id": "out-2",
                "event_type": "shopping_created",
                "target_type": "numbers",
                "target_group_id": None,
                "target_numbers": ["081234567890", "+62 813 0000 1111"],
                "message": "Daftar belanja baru",
            },
            {
                "id": "out-3",
                "event_type": "budget_alert",
                "target_type": "group",
                "target_group_id": "fail-group@g.us",
                "target_numbers": [],
                "message": "Budget alert",
            },
        ]
        client = FakeSupabaseClient(
            rpcs={
                "claim_pending_whatsapp_outbox": claimed_rows,
                "complete_whatsapp_outbox": {"found": True},
            }
        )
        sent_log: List[Tuple[str, str]] = []

        async def fake_sender(chat_id: str, msg: str) -> Dict[str, Any]:
            sent_log.append((chat_id, msg))
            if chat_id == "fail-group@g.us":
                return {"error": "bridge disconnected"}
            return {"success": True, "message_id": "msg-ok"}

        stats = asyncio.run(
            process_outbox_once(
                client=client,
                sender_fn=fake_sender,
                require_whatsapp_enabled=False,
            )
        )
        self.assertEqual(stats, {"claimed": 3, "sent": 2, "failed": 1})
        self.assertEqual(
            [c for c, _ in sent_log],
            ["120363000111@g.us", "6281234567890", "6281300001111", "fail-group@g.us"],
        )
        completions = [p for fn, p in client.rpc_calls if fn == "complete_whatsapp_outbox"]
        self.assertEqual(len(completions), 3)
        self.assertTrue(completions[0]["p_success"])
        self.assertTrue(completions[1]["p_success"])
        self.assertFalse(completions[2]["p_success"])
        self.assertIn("bridge disconnected", completions[2]["p_error"])


class TestPluginRegistration(unittest.TestCase):
    def test_register_wires_all_tools_and_unload(self):
        registered_tools = []
        unload_cbs = []

        class DummyCtx:
            def register_tool(self, **kwargs):
                registered_tools.append(kwargs)

            def on_unload(self, cb):
                unload_cbs.append(cb)

        register(DummyCtx())
        self.assertEqual(len(registered_tools), len(TOOLS))
        self.assertTrue(all(t["toolset"] == "famfin" for t in registered_tools))
        self.assertEqual(len(unload_cbs), 1)


if __name__ == "__main__":
    unittest.main()
