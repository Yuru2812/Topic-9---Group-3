"""Starter QA test matrix for Topic 9 settlement engine & validator.

Phụ trách chính: M03 - Đậu Cao Dũng (nhánh feature/m03-tests-qa).
Hướng dẫn: Khi M06 (Huy) và M04 (Khang) merge xong engine & validator,
hãy bỏ decorator @pytest.mark.skip và bổ sung thêm các edge cases của bạn.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import pytest

from src.models import DiscountRule, SplitType, load_ledger_from_json
from src.settlement_engine import (
    allocate_discount,
    allocate_with_largest_remainder,
    compute_allocations,
    compute_net_balances,
    compute_tx_gross_shares,
    simplify_debts,
)

SAMPLE_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_trip.json"


def test_topic9_canonical_scenario_proportional() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    balances = compute_net_balances(ledger)
    assert balances == {"An": 493_000, "Binh": -603_000, "Chi": 110_000}
    assert sum(balances.values()) == 0

    transfers = simplify_debts(balances)
    assert len(transfers) <= 2


def test_topic9_equal_discount_variant() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    ledger.transactions[2].discount_rule = DiscountRule.EQUAL
    balances = compute_net_balances(ledger)
    assert balances == {"An": 490_000, "Binh": -600_000, "Chi": 110_000}
    assert sum(balances.values()) == 0


def test_topic9_variant_where_chi_is_a_diner() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    dinner = ledger.transactions[2]
    dinner.line_items[0].weights_map = {"Chi": 1}
    dinner.line_items[2].weights_map = {"Chi": 1, "Binh": 1}

    assert compute_net_balances(ledger) == {
        "An": 700_000,
        "Binh": -603_000,
        "Chi": -97_000,
    }


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        (1, {"An": 1, "Binh": 0, "Chi": 0}),
        (2, {"An": 1, "Binh": 1, "Chi": 0}),
    ],
)
def test_largest_remainder_ties_use_participant_id(
    amount: int, expected: dict[str, int]
) -> None:
    assert allocate_with_largest_remainder(
        amount, {"Chi": 1, "Binh": 1, "An": 1}
    ) == expected


def test_largest_remainder_rejects_negative_amount_and_zero_weights() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        allocate_with_largest_remainder(-1, {"An": 1})
    with pytest.raises(ValueError, match="positive weight"):
        allocate_with_largest_remainder(10, {"An": 0, "Binh": 0})


def test_equal_discount_rejects_negative_net_share() -> None:
    with pytest.raises(ValueError, match="cannot exceed a participant"):
        allocate_discount({"An": 10, "Binh": 90}, 40, DiscountRule.EQUAL)


def test_refund_rounding_is_shared_with_equal_discount_validation_case() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    dinner = ledger.transactions[2]
    dinner.gross_amount = 5
    dinner.discount_amount = 3
    dinner.discount_rule = DiscountRule.EQUAL
    dinner.line_items = [
        replace(
            dinner.line_items[0],
            item_id="LI01",
            amount=1,
            split_type=SplitType.INDIVIDUAL,
            weights_map={"An": 1},
        ),
        replace(
            dinner.line_items[1],
            item_id="LI02",
            amount=4,
            split_type=SplitType.WEIGHTED,
            weights_map={"An": 1, "Binh": 2},
        ),
    ]
    refund = ledger.transactions[1]
    refund.parent_tx_id = dinner.tx_id
    refund.gross_amount = 2

    assert compute_tx_gross_shares(
        dinner, [refund], ledger.active_participant_ids()
    ) == {"An": 1, "Binh": 2, "Chi": 0}
    with pytest.raises(
        ValueError,
        match=r"expense 'TX03': discount allocation cannot exceed a participant's gross share \(An: 2 > 1\)",
    ):
        compute_allocations(ledger)


def test_refund_rounding_opposite_case_remains_valid() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    dinner = ledger.transactions[2]
    dinner.gross_amount = 4
    dinner.discount_amount = 3
    dinner.discount_rule = DiscountRule.EQUAL
    dinner.line_items = [
        replace(
            dinner.line_items[0],
            item_id="LI01",
            amount=1,
            split_type=SplitType.WEIGHTED,
            weights_map={"An": 1, "Binh": 1},
        ),
        replace(
            dinner.line_items[1],
            item_id="LI02",
            amount=3,
            split_type=SplitType.WEIGHTED,
            weights_map={"An": 1, "Binh": 4},
        ),
    ]
    refund = ledger.transactions[1]
    refund.parent_tx_id = dinner.tx_id
    refund.gross_amount = 1

    assert compute_tx_gross_shares(
        dinner, [refund], ledger.active_participant_ids()
    ) == {"An": 2, "Binh": 1, "Chi": 0}
    dinner_allocations = [
        allocation
        for allocation in compute_allocations(ledger)
        if allocation.tx_id == dinner.tx_id
    ]
    assert {
        allocation.participant_id: allocation.net_share
        for allocation in dinner_allocations
    } == {"An": 0, "Binh": 0, "Chi": 0}


def test_compute_tx_gross_shares_supports_participant_sets_and_multiple_refunds() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    room, refund_one, _ = ledger.transactions
    refund_two = replace(refund_one, tx_id="TX04", gross_amount=200_000)
    participant_set = set(ledger.active_participant_ids())

    assert compute_tx_gross_shares(room, (), participant_set) == {
        "An": 600_000,
        "Binh": 300_000,
        "Chi": 300_000,
    }
    assert compute_tx_gross_shares(
        room, [refund_one, refund_two], participant_set
    ) == {
        "An": 400_000,
        "Binh": 200_000,
        "Chi": 200_000,
    }


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        (
            lambda ledger: setattr(ledger.transactions[2], "gross_amount", 400_001),
            "line items",
        ),
        (
            lambda ledger: setattr(ledger.transactions[1], "parent_tx_id", "missing"),
            "missing or non-expense",
        ),
        (
            lambda ledger: setattr(
                ledger.transactions[1], "gross_amount", 1_200_001
            ),
            "exceeds effective paid",
        ),
    ],
)
def test_invalid_refund_or_line_item_total_is_rejected(mutation, message: str) -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    mutation(ledger)

    with pytest.raises(ValueError, match=message):
        compute_net_balances(ledger)


def test_full_refund_and_empty_ledger_balances() -> None:
    ledger = load_ledger_from_json(SAMPLE_PATH)
    ledger.transactions = ledger.transactions[:2]
    ledger.transactions[1].gross_amount = 1_200_000
    assert compute_net_balances(ledger) == {
        "An": 1_200_000,
        "Binh": -1_200_000,
        "Chi": 0,
    }

    ledger.transactions = []
    assert compute_net_balances(ledger) == {"An": 0, "Binh": 0, "Chi": 0}


def test_debt_simplification_conserves_balances_and_handles_zero() -> None:
    transfers = simplify_debts({"An": 493_000, "Binh": -603_000, "Chi": 110_000})
    assert [
        (transfer.from_participant, transfer.to_participant, transfer.amount)
        for transfer in transfers
    ] == [
        ("Binh", "An", 493_000),
        ("Binh", "Chi", 110_000),
    ]
    assert len(transfers) <= 2
    assert simplify_debts({"An": 0, "Binh": 0}) == []


def test_debt_simplification_rejects_unbalanced_input() -> None:
    with pytest.raises(ValueError, match="sum to zero"):
        simplify_debts({"An": 10, "Binh": -9})
