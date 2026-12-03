"""Agreement Gate state machine & Audit Log controller for Topic 9.

Phụ trách chính: M01 - Nguyễn Phi Bảo Bình (nhánh feature/m01-workflow-controller).
"""

from __future__ import annotations

from typing import Any, Callable

from src.models import ApprovalState, AuditEntry, Transfer, TripLedger


class WorkflowError(Exception):
    """Raised when an invalid Agreement Gate transition or guard violation occurs."""


class WorkflowController:
    """Controls the lifecycle: DRAFT -> PENDING_REVIEW -> DISPUTED -> LOCKED -> SETTLED."""

    def __init__(self, ledger: TripLedger) -> None:
        self.ledger = ledger

    def submit_for_review(
        self,
        actor: str,
        validation_issues: list[Any] | None = None,
        net_balances: dict[str, int] | None = None,
    ) -> ApprovalState:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def record_approval(self, participant_id: str, comment: str = "") -> bool:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def raise_dispute(
        self, participant_id: str, reason: str, tx_id: str | None = None
    ) -> ApprovalState:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def reopen_and_edit(
        self,
        actor: str,
        reason: str,
        edit_fn: Callable[[TripLedger], None] | None = None,
    ) -> ApprovalState:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def can_lock(self) -> bool:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def lock_ledger(
        self, actor: str, transfers: list[Transfer] | None = None
    ) -> ApprovalState:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def mark_transfer_paid(self, actor: str, transfer_index: int) -> ApprovalState:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def mark_settled(self, actor: str) -> ApprovalState:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def get_approval_summary(self) -> dict[str, Any]:
        raise NotImplementedError("Implemented on branch feature/m01-workflow-controller")

    def get_audit_log(self) -> list[AuditEntry]:
        return list(self.ledger.approval_state.audit_log)
