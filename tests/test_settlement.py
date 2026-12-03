"""Starter QA test matrix for Topic 9 settlement engine & validator.

Phụ trách chính: M03 - Đậu Cao Dũng (nhánh feature/m03-tests-qa).
Hướng dẫn: Khi M06 (Huy) và M04 (Khang) merge xong engine & validator,
hãy bỏ decorator @pytest.mark.skip và bổ sung thêm các edge cases của bạn.
"""

from __future__ import annotations

from pathlib import Path
import pytest

from src.models import DiscountRule, load_ledger_from_json
from src.settlement_engine import compute_net_balances, simplify_debts

SAMPLE_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_trip.json"


@pytest.mark.skip(reason="TODO(M03 & M06): Unskip after M06 implements settlement_engine.py")
def test_topic9_canonical_scenario_proportional() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    balances = compute_net_balances(ledger)
    assert balances == {"An": 493_000, "Binh": -603_000, "Chi": 110_000}
    assert sum(balances.values()) == 0

    transfers = simplify_debts(balances)
    assert len(transfers) <= 2


@pytest.mark.skip(reason="TODO(M03 & M06): Unskip after M06 implements settlement_engine.py")
def test_topic9_equal_discount_variant() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    ledger.transactions[2].discount_rule = DiscountRule.EQUAL
    balances = compute_net_balances(ledger)
    assert balances == {"An": 490_000, "Binh": -600_000, "Chi": 110_000}
    assert sum(balances.values()) == 0
