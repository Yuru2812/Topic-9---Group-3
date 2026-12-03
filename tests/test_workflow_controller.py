"""Comprehensive unit tests for M01 WorkflowController (Agreement Gate & Audit Log)."""

from __future__ import annotations

from pathlib import Path
import pytest

from src.models import (
    ApprovalDecision,
    DiscountRule,
    Transfer,
    TripLedger,
    TxStatus,
    WorkflowState,
    load_ledger_from_json,
)
from src.workflow_controller import WorkflowController, WorkflowError

SAMPLE_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_trip.json"


def _sample_ledger() -> TripLedger:
    return load_ledger_from_json(SAMPLE_PATH)


def test_happy_path_draft_to_settled() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)

    assert ctrl.get_approval_summary()["state"] == WorkflowState.DRAFT.value
    ctrl.submit_for_review(
        actor="An",
        net_balances={"An": 493_000, "Binh": -603_000, "Chi": 110_000},
    )
    assert ledger.approval_state.workflow_state == WorkflowState.PENDING_REVIEW
    assert ctrl.can_lock() is False

    assert ctrl.record_approval("An", "Room + dinner looks good") is False
    assert ctrl.record_approval("Binh") is False
    assert ctrl.record_approval("Chi") is True

    transfers = [
        Transfer(from_participant="Binh", to_participant="An", amount=493_000),
        Transfer(from_participant="Binh", to_participant="Chi", amount=110_000),
    ]
    ctrl.lock_ledger(actor="An", transfers=transfers)
    assert ledger.approval_state.workflow_state == WorkflowState.LOCKED

    ctrl.mark_transfer_paid(actor="Binh", transfer_index=0)
    assert ledger.approval_state.workflow_state == WorkflowState.LOCKED

    ctrl.mark_transfer_paid(actor="Binh", transfer_index=1)
    assert ledger.approval_state.workflow_state == WorkflowState.SETTLED

    actions = [entry.action for entry in ctrl.get_audit_log()]
    assert actions == [
        "SUBMIT_FOR_REVIEW",
        "APPROVE",
        "APPROVE",
        "APPROVE",
        "LOCK_LEDGER",
        "MARK_TRANSFER_PAID",
        "MARK_TRANSFER_PAID",
        "MARK_SETTLED",
    ]


def test_submit_blocked_when_needs_clarification() -> None:
    ledger = _sample_ledger()
    ledger.transactions[2].status = TxStatus.NEEDS_CLARIFICATION
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="TX03"):
        ctrl.submit_for_review(actor="An")
    assert ledger.approval_state.workflow_state == WorkflowState.DRAFT


def test_submit_blocked_when_missing_proof_ref() -> None:
    ledger = _sample_ledger()
    ledger.transactions[1].proof_ref = "   "
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="TX02"):
        ctrl.submit_for_review(actor="An")


def test_submit_blocked_when_validation_issues_exist() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="validation issue"):
        ctrl.submit_for_review(actor="An", validation_issues=["Missing payer"])


def test_submit_blocked_on_empty_transactions() -> None:
    ledger = _sample_ledger()
    ledger.transactions.clear()
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="empty transaction"):
        ctrl.submit_for_review(actor="An")


def test_submit_blocked_when_zero_sum_invariant_violated() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="Zero-sum invariant"):
        ctrl.submit_for_review(
            actor="An",
            net_balances={"An": 493_000, "Binh": -600_000, "Chi": 110_000},
        )


def test_lock_blocked_when_approval_partial() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    ctrl.record_approval("An")
    ctrl.record_approval("Chi")

    summary = ctrl.get_approval_summary()
    assert summary["approved_count"] == 2
    assert summary["pending_members"] == ["Binh"]
    assert summary["can_lock"] is False

    with pytest.raises(WorkflowError, match="Binh"):
        ctrl.lock_ledger(actor="An")


def test_dispute_requires_non_empty_reason() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")

    with pytest.raises(WorkflowError, match="reason"):
        ctrl.raise_dispute(participant_id="Binh", reason="   ", tx_id="TX03")


def test_dispute_and_reopen_resets_approvals_and_bumps_version() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    ctrl.record_approval("An")
    ctrl.record_approval("Chi")

    ctrl.raise_dispute(
        participant_id="Binh",
        reason="Muốn chuyển giảm giá 40k sang chia đều EQUAL",
        tx_id="TX03",
    )
    assert ledger.approval_state.workflow_state == WorkflowState.DISPUTED
    assert ctrl.get_approval_summary()["disputed_members"] == ["Binh"]

    def switch_to_equal(target: TripLedger) -> None:
        target.transactions[2].discount_rule = DiscountRule.EQUAL

    ctrl.reopen_and_edit(
        actor="An",
        reason="Chuyển TX03 sang EQUAL theo đề nghị của Bình",
        edit_fn=switch_to_equal,
    )

    assert ledger.transactions[2].discount_rule == DiscountRule.EQUAL
    assert ledger.approval_state.version == 2
    assert ledger.approval_state.workflow_state == WorkflowState.DRAFT
    assert ledger.approval_state.approvals == {
        "An": ApprovalDecision.PENDING,
        "Binh": ApprovalDecision.PENDING,
        "Chi": ApprovalDecision.PENDING,
    }

    # Phải gửi duyệt lại và cả 3 người duyệt mới khóa được v2
    ctrl.submit_for_review(actor="An")
    assert ctrl.record_approval("An") is False
    assert ctrl.record_approval("Binh") is False
    assert ctrl.record_approval("Chi") is True
    ctrl.lock_ledger(actor="An")
    assert ledger.approval_state.version == 2
    assert ledger.approval_state.workflow_state == WorkflowState.LOCKED


def test_edit_during_pending_review_resets_approvals() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    ctrl.record_approval("An")

    ctrl.reopen_and_edit(actor="An", reason="Bổ sung ghi chú TX01")
    assert ledger.approval_state.version == 2
    assert ledger.approval_state.workflow_state == WorkflowState.DRAFT
    assert ledger.approval_state.approvals["An"] == ApprovalDecision.PENDING


def test_immutability_after_locked_and_settled() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    for pid in ["An", "Binh", "Chi"]:
        ctrl.record_approval(pid)
    ctrl.lock_ledger(actor="An", transfers=[])

    with pytest.raises(WorkflowError, match="immutable"):
        ctrl.reopen_and_edit(actor="An", reason="Sửa chui sau khóa sổ")
    with pytest.raises(WorkflowError, match="PENDING_REVIEW"):
        ctrl.raise_dispute(participant_id="Binh", reason="Thử khiếu nại sau khóa")
    with pytest.raises(WorkflowError, match="PENDING_REVIEW"):
        ctrl.record_approval("An")

    ctrl.mark_settled(actor="An")
    assert ledger.approval_state.workflow_state == WorkflowState.SETTLED

    with pytest.raises(WorkflowError, match="immutable"):
        ctrl.reopen_and_edit(actor="An", reason="Sửa sau quyết toán")


def test_unknown_or_inactive_participant_rejected() -> None:
    ledger = _sample_ledger()
    ledger.participants[2].active = False
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")

    with pytest.raises(WorkflowError, match="not an active member"):
        ctrl.record_approval("Chi")
    with pytest.raises(WorkflowError, match="not an active member"):
        ctrl.raise_dispute("Dung", "Không hợp lệ")


def test_mark_settled_blocked_when_unpaid_transfers_exist() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    for pid in ["An", "Binh", "Chi"]:
        ctrl.record_approval(pid)
    ctrl.lock_ledger(
        actor="An",
        transfers=[Transfer(from_participant="Binh", to_participant="An", amount=493_000)],
    )

    with pytest.raises(WorkflowError, match="unpaid transfers"):
        ctrl.mark_settled(actor="An")


def test_ledger_round_trip_preserves_approval_and_audit_log() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    ctrl.record_approval("An", "OK")

    rebuilt = TripLedger.from_dict(ledger.to_dict())
    assert rebuilt.approval_state.workflow_state == WorkflowState.PENDING_REVIEW
    assert rebuilt.approval_state.approvals["An"] == ApprovalDecision.APPROVED
    assert len(rebuilt.approval_state.audit_log) == 2
    assert rebuilt.approval_state.audit_log[1].reason == "OK"



def test_lock_blocked_when_no_active_participants() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    for p in ledger.participants:
        p.active = False

    assert ctrl.can_lock() is False
    with pytest.raises(WorkflowError, match="without active participants"):
        ctrl.lock_ledger(actor="An")


def test_submit_rejects_empty_missing_extra_or_bool_net_balances() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="match active participants"):
        ctrl.submit_for_review(actor="An", net_balances={})

    with pytest.raises(WorkflowError, match="missing="):
        ctrl.submit_for_review(actor="An", net_balances={"An": 100, "Binh": -100})

    with pytest.raises(WorkflowError, match="extra="):
        ctrl.submit_for_review(
            actor="An",
            net_balances={"An": 100, "Binh": -100, "Chi": 0, "Dung": 0},
        )

    with pytest.raises(WorkflowError, match="integer VND amount"):
        ctrl.submit_for_review(
            actor="An",
            net_balances={"An": True, "Binh": -1, "Chi": 0},  # type: ignore[dict-item]
        )


def test_submit_blocks_literal_none_proof_ref() -> None:
    ledger = _sample_ledger()
    ledger.transactions[0].proof_ref = "None"
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="TX01"):
        ctrl.submit_for_review(actor="An")


def test_reopen_and_edit_exception_still_resets_approvals_and_moves_to_draft() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    ctrl.record_approval("An")
    ctrl.record_approval("Chi")

    def failing_edit(target: TripLedger) -> None:
        target.transactions[0].notes = "Sửa dở dang trước khi lỗi"
        raise RuntimeError("Simulated UI callback crash")

    with pytest.raises(RuntimeError, match="Simulated UI callback crash"):
        ctrl.reopen_and_edit(actor="An", reason="Cập nhật chứng từ", edit_fn=failing_edit)

    assert ledger.approval_state.version == 2
    assert ledger.approval_state.workflow_state == WorkflowState.DRAFT
    assert ledger.approval_state.approvals == {
        "An": ApprovalDecision.PENDING,
        "Binh": ApprovalDecision.PENDING,
        "Chi": ApprovalDecision.PENDING,
    }
    assert any(entry.action == "REOPEN_AND_EDIT" for entry in ctrl.get_audit_log())


def test_mark_transfer_paid_on_empty_transfers_has_clean_error() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    for pid in ["An", "Binh", "Chi"]:
        ctrl.record_approval(pid)
    ctrl.lock_ledger(actor="An", transfers=[])

    with pytest.raises(WorkflowError, match="No transfers available"):
        ctrl.mark_transfer_paid(actor="An", transfer_index=0)


def test_record_approval_is_idempotent() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")

    assert ctrl.record_approval("An", "Lần 1") is False
    assert ctrl.record_approval("An", "Lần 2 bấm nhầm") is False

    approve_logs = [
        e for e in ctrl.get_audit_log() if e.action == "APPROVE" and e.actor == "An"
    ]
    assert len(approve_logs) == 1


def test_raise_dispute_rejects_unknown_tx_id() -> None:
    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")

    with pytest.raises(WorkflowError, match="TX999"):
        ctrl.raise_dispute(participant_id="Binh", reason="Sai số tiền", tx_id="TX999")



def test_submit_blocks_literal_null_proof_ref() -> None:
    ledger = _sample_ledger()
    ledger.transactions[0].proof_ref = "null"
    ctrl = WorkflowController(ledger)

    with pytest.raises(WorkflowError, match="TX01"):
        ctrl.submit_for_review(actor="An")


def test_reopen_and_edit_resyncs_approvals_when_participants_change() -> None:
    from src.models import Participant

    ledger = _sample_ledger()
    ctrl = WorkflowController(ledger)
    ctrl.submit_for_review(actor="An")
    ctrl.record_approval("An")

    def update_members(target: TripLedger) -> None:
        target.participants[2].active = False  # Deactivate Chi
        target.participants.append(Participant(participant_id="Dung", name="Dũng", active=True))

    ctrl.reopen_and_edit(
        actor="An",
        reason="Đổi Chi thành Dũng trong chuyến đi",
        edit_fn=update_members,
    )

    assert ledger.approval_state.version == 2
    assert ledger.approval_state.workflow_state == WorkflowState.DRAFT
    assert ledger.approval_state.approvals == {
        "An": ApprovalDecision.PENDING,
        "Binh": ApprovalDecision.PENDING,
        "Dung": ApprovalDecision.PENDING,
    }
