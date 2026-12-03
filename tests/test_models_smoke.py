"""Smoke tests verifying the frozen Data Contract and Topic 9 sample dataset."""

from __future__ import annotations

from pathlib import Path

from src.models import (
    ApprovalDecision,
    DiscountRule,
    TripLedger,
    TxStatus,
    TxType,
    WorkflowState,
    load_ledger_from_json,
)


def test_load_sample_trip_json() -> None:
    sample_path = Path(__file__).resolve().parents[1] / "data" / "sample_trip.json"
    ledger = load_ledger_from_json(sample_path)

    assert ledger.active_participant_ids() == ["An", "Binh", "Chi"]
    assert len(ledger.transactions) == 3

    tx_room, tx_refund, tx_dinner = ledger.transactions
    assert tx_room.tx_type == TxType.EXPENSE
    assert tx_room.payer_id == "An"
    assert tx_room.gross_amount == 1_200_000
    assert tx_room.line_items[0].weights_map == {"An": 2, "Binh": 1, "Chi": 1}

    assert tx_refund.tx_type == TxType.REFUND
    assert tx_refund.parent_tx_id == "TX01"
    assert tx_refund.refund_recipient_id == "Binh"
    assert tx_refund.gross_amount == 200_000

    assert tx_dinner.tx_type == TxType.EXPENSE
    assert tx_dinner.payer_id == "Chi"
    assert tx_dinner.discount_amount == 40_000
    assert tx_dinner.discount_rule == DiscountRule.PROPORTIONAL
    assert sum(li.amount for li in tx_dinner.line_items) == tx_dinner.gross_amount


def test_trip_ledger_round_trip() -> None:
    sample_path = Path(__file__).resolve().parents[1] / "data" / "sample_trip.json"
    original = load_ledger_from_json(sample_path)
    rebuilt = TripLedger.from_dict(original.to_dict())

    assert rebuilt.to_dict() == original.to_dict()
    assert rebuilt.approval_state.workflow_state == WorkflowState.DRAFT
    assert rebuilt.approval_state.approvals == {
        "An": ApprovalDecision.PENDING,
        "Binh": ApprovalDecision.PENDING,
        "Chi": ApprovalDecision.PENDING,
    }
    assert all(tx.status == TxStatus.VALID for tx in rebuilt.transactions)
