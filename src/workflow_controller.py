"""Agreement Gate state machine & Audit Log controller for Topic 9.

Phụ trách chính: M01 - Nguyễn Phi Bảo Bình (nhánh feature/m01-workflow-controller).
Quản lý vòng đời đồng thuận nhóm:
    DRAFT -> PENDING_REVIEW <-> DISPUTED -> LOCKED -> SETTLED
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable

from src.models import (
    ApprovalDecision,
    ApprovalState,
    AuditEntry,
    Transfer,
    TripLedger,
    TxStatus,
    WorkflowState,
)


class WorkflowError(Exception):
    """Raised when an invalid Agreement Gate transition or guard violation occurs."""


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class WorkflowController:
    """Controls the Agreement Gate lifecycle and maintains an immutable Audit Log."""

    def __init__(self, ledger: TripLedger) -> None:
        self.ledger = ledger
        self._sync_active_approvals(reset_existing=False)

    def _active_ids(self) -> list[str]:
        return self.ledger.active_participant_ids()

    def _sync_active_approvals(self, reset_existing: bool) -> None:
        active_ids = self._active_ids()
        current = self.ledger.approval_state.approvals
        if reset_existing or not current:
            self.ledger.approval_state.approvals = {
                pid: ApprovalDecision.PENDING for pid in active_ids
            }
            return

        synced: dict[str, ApprovalDecision] = {}
        for pid in active_ids:
            synced[pid] = current.get(pid, ApprovalDecision.PENDING)
        self.ledger.approval_state.approvals = synced

    def _require_non_empty_actor(self, actor: str) -> str:
        clean = actor.strip()
        if not clean:
            raise WorkflowError("Actor must be a non-empty identifier.")
        return clean

    def _require_active_participant(self, participant_id: str) -> str:
        if participant_id not in self._active_ids():
            raise WorkflowError(
                f"Participant '{participant_id}' is not an active member of this trip."
            )
        return participant_id

    def _has_valid_proof(self, proof_ref: Any) -> bool:
        """Reject empty strings, None, or literal 'none'/'null' strings."""
        if proof_ref is None or not isinstance(proof_ref, str):
            return False
        cleaned = proof_ref.strip()
        return bool(cleaned) and cleaned.lower() not in {"none", "null"}

    def _append_audit(
        self, actor: str, action: str, reason: str = "", details: str = ""
    ) -> None:
        self.ledger.approval_state.audit_log.append(
            AuditEntry(
                timestamp=_utc_timestamp(),
                version=self.ledger.approval_state.version,
                actor=actor,
                action=action,
                reason=reason,
                details=details,
            )
        )

    def submit_for_review(
        self,
        actor: str,
        validation_issues: list[Any] | None = None,
        net_balances: dict[str, int] | None = None,
    ) -> ApprovalState:
        """Validate readiness guards and open group review (DRAFT -> PENDING_REVIEW)."""
        clean_actor = self._require_non_empty_actor(actor)
        state = self.ledger.approval_state.workflow_state
        if state != WorkflowState.DRAFT:
            raise WorkflowError(
                f"Can only submit for review from DRAFT state (current: {state.value})."
            )

        active_ids = self._active_ids()
        if not active_ids:
            raise WorkflowError("Cannot submit for review without active participants.")

        if not self.ledger.transactions:
            raise WorkflowError("Cannot submit for review with an empty transaction ledger.")

        unclarified = [
            tx.tx_id
            for tx in self.ledger.transactions
            if tx.status == TxStatus.NEEDS_CLARIFICATION or not self._has_valid_proof(tx.proof_ref)
        ]
        if unclarified:
            raise WorkflowError(
                "Cannot submit for review while transactions lack clarification or proof: "
                + ", ".join(unclarified)
            )

        if validation_issues:
            raise WorkflowError(
                f"Cannot submit for review with {len(validation_issues)} validation issue(s)."
            )

        if net_balances is not None:
            if not isinstance(net_balances, dict):
                raise WorkflowError("net_balances must be a dict mapping participant_id to int.")
            expected_keys = set(active_ids)
            provided_keys = set(net_balances.keys())
            if provided_keys != expected_keys:
                missing = sorted(expected_keys - provided_keys)
                extra = sorted(provided_keys - expected_keys)
                raise WorkflowError(
                    f"net_balances keys must match active participants (missing={missing}, extra={extra})."
                )
            for pid, amount in net_balances.items():
                if not isinstance(amount, int) or isinstance(amount, bool):
                    raise WorkflowError(
                        f"net_balances['{pid}'] must be an integer VND amount, got {type(amount).__name__}."
                    )
            total = sum(net_balances.values())
            if total != 0:
                raise WorkflowError(
                    f"Zero-sum invariant violated: sum(net_balances) = {total} != 0."
                )

        self._sync_active_approvals(reset_existing=True)
        self.ledger.approval_state.workflow_state = WorkflowState.PENDING_REVIEW
        self._append_audit(
            actor=clean_actor,
            action="SUBMIT_FOR_REVIEW",
            details=f"Submitted {len(self.ledger.transactions)} transaction(s) for group review.",
        )
        return self.ledger.approval_state

    def record_approval(self, participant_id: str, comment: str = "") -> bool:
        """Record an APPROVED decision idempotently during PENDING_REVIEW."""
        state = self.ledger.approval_state.workflow_state
        if state != WorkflowState.PENDING_REVIEW:
            raise WorkflowError(
                f"Approvals are only accepted in PENDING_REVIEW state (current: {state.value})."
            )

        pid = self._require_active_participant(participant_id)
        if self.ledger.approval_state.approvals.get(pid) == ApprovalDecision.APPROVED:
            return self.can_lock()

        self.ledger.approval_state.approvals[pid] = ApprovalDecision.APPROVED
        self._append_audit(
            actor=pid,
            action="APPROVE",
            reason=comment.strip(),
            details=f"{pid} approved version v{self.ledger.approval_state.version}.",
        )
        return self.can_lock()

    def raise_dispute(
        self, participant_id: str, reason: str, tx_id: str | None = None
    ) -> ApprovalState:
        """Flag a discrepancy and move workflow to DISPUTED."""
        state = self.ledger.approval_state.workflow_state
        if state not in (WorkflowState.PENDING_REVIEW, WorkflowState.DISPUTED):
            raise WorkflowError(
                f"Disputes can only be raised in PENDING_REVIEW or DISPUTED state (current: {state.value})."
            )

        pid = self._require_active_participant(participant_id)
        clean_reason = reason.strip()
        if not clean_reason:
            raise WorkflowError("A non-empty reason is required when raising a dispute.")

        detail = "general_ledger"
        if tx_id is not None:
            clean_tx_id = tx_id.strip()
            known_tx_ids = {tx.tx_id for tx in self.ledger.transactions}
            if not clean_tx_id or clean_tx_id not in known_tx_ids:
                raise WorkflowError(
                    f"Transaction '{tx_id}' does not exist in this ledger."
                )
            detail = f"tx_id={clean_tx_id}"

        self.ledger.approval_state.approvals[pid] = ApprovalDecision.DISPUTED
        self.ledger.approval_state.workflow_state = WorkflowState.DISPUTED
        self._append_audit(
            actor=pid,
            action="RAISE_DISPUTE",
            reason=clean_reason,
            details=detail,
        )
        return self.ledger.approval_state

    def reopen_and_edit(
        self,
        actor: str,
        reason: str,
        edit_fn: Callable[[TripLedger], None] | None = None,
    ) -> ApprovalState:
        """Bump version, reset approvals, move to DRAFT, and log BEFORE applying edit_fn."""
        clean_actor = self._require_non_empty_actor(actor)
        state = self.ledger.approval_state.workflow_state
        if state not in (WorkflowState.PENDING_REVIEW, WorkflowState.DISPUTED):
            raise WorkflowError(
                f"Cannot reopen and edit from state {state.value}; locked/settled ledgers are immutable."
            )

        clean_reason = reason.strip()
        if not clean_reason:
            raise WorkflowError("A non-empty reason is required to reopen and edit the ledger.")

        # Invalidate prior approvals and leave PENDING_REVIEW before running edit_fn
        # so an exception inside edit_fn can never leave partial edits under stale APPROVED votes.
        self.ledger.approval_state.version += 1
        self._sync_active_approvals(reset_existing=True)
        self.ledger.approval_state.workflow_state = WorkflowState.DRAFT
        self._append_audit(
            actor=clean_actor,
            action="REOPEN_AND_EDIT",
            reason=clean_reason,
            details=f"Bumped version to v{self.ledger.approval_state.version} and reset all approvals to PENDING.",
        )

        if edit_fn is not None:
            try:
                edit_fn(self.ledger)
            finally:
                self._sync_active_approvals(reset_existing=True)

        return self.ledger.approval_state

    def can_lock(self) -> bool:
        """Return True iff ledger is in PENDING_REVIEW and 100% of active members approved."""
        if self.ledger.approval_state.workflow_state != WorkflowState.PENDING_REVIEW:
            return False
        active_ids = self._active_ids()
        if not active_ids:
            return False
        approvals = self.ledger.approval_state.approvals
        return all(approvals.get(pid) == ApprovalDecision.APPROVED for pid in active_ids)

    def lock_ledger(
        self, actor: str, transfers: list[Transfer] | None = None
    ) -> ApprovalState:
        """Lock the ledger once unanimous approval is reached (PENDING_REVIEW -> LOCKED)."""
        clean_actor = self._require_non_empty_actor(actor)
        state = self.ledger.approval_state.workflow_state
        if state != WorkflowState.PENDING_REVIEW:
            raise WorkflowError(
                f"Can only lock ledger from PENDING_REVIEW state (current: {state.value})."
            )

        active_ids = self._active_ids()
        if not active_ids:
            raise WorkflowError("Cannot lock ledger without active participants.")

        approvals = self.ledger.approval_state.approvals
        unapproved = [
            pid for pid in active_ids if approvals.get(pid) != ApprovalDecision.APPROVED
        ]
        if unapproved:
            raise WorkflowError(
                "Cannot lock ledger; waiting for approval from: " + ", ".join(unapproved)
            )

        if transfers is not None:
            self.ledger.transfers = list(transfers)

        self.ledger.approval_state.workflow_state = WorkflowState.LOCKED
        self._append_audit(
            actor=clean_actor,
            action="LOCK_LEDGER",
            details=f"Locked v{self.ledger.approval_state.version} with {len(self.ledger.transfers)} transfer(s).",
        )
        return self.ledger.approval_state

    def mark_transfer_paid(self, actor: str, transfer_index: int) -> ApprovalState:
        """Mark an individual settlement transfer as paid; auto-settles when all are paid."""
        clean_actor = self._require_non_empty_actor(actor)
        state = self.ledger.approval_state.workflow_state
        if state != WorkflowState.LOCKED:
            raise WorkflowError(
                f"Transfers can only be marked paid in LOCKED state (current: {state.value})."
            )

        if not self.ledger.transfers:
            raise WorkflowError("No transfers available to mark paid.")

        if transfer_index < 0 or transfer_index >= len(self.ledger.transfers):
            raise WorkflowError(
                f"Transfer index {transfer_index} out of range (0..{len(self.ledger.transfers) - 1})."
            )

        transfer = self.ledger.transfers[transfer_index]
        if transfer.paid:
            raise WorkflowError(f"Transfer #{transfer_index} is already marked paid.")

        transfer.paid = True
        self._append_audit(
            actor=clean_actor,
            action="MARK_TRANSFER_PAID",
            details=f"{transfer.from_participant} -> {transfer.to_participant}: {transfer.amount} {self.ledger.currency}",
        )

        if all(t.paid for t in self.ledger.transfers):
            self.ledger.approval_state.workflow_state = WorkflowState.SETTLED
            self._append_audit(
                actor=clean_actor,
                action="MARK_SETTLED",
                details="All settlement transfers confirmed paid.",
            )

        return self.ledger.approval_state

    def mark_settled(self, actor: str) -> ApprovalState:
        """Explicitly transition LOCKED -> SETTLED when no unpaid transfers remain."""
        clean_actor = self._require_non_empty_actor(actor)
        state = self.ledger.approval_state.workflow_state
        if state != WorkflowState.LOCKED:
            raise WorkflowError(
                f"Can only mark settled from LOCKED state (current: {state.value})."
            )

        unpaid = [
            f"{t.from_participant}->{t.to_participant}"
            for t in self.ledger.transfers
            if not t.paid
        ]
        if unpaid:
            raise WorkflowError(
                "Cannot settle while unpaid transfers remain: " + ", ".join(unpaid)
            )

        self.ledger.approval_state.workflow_state = WorkflowState.SETTLED
        self._append_audit(
            actor=clean_actor,
            action="MARK_SETTLED",
            details="Ledger marked settled.",
        )
        return self.ledger.approval_state

    def get_approval_summary(self) -> dict[str, Any]:
        """Return a UI-ready summary of the current Agreement Gate state."""
        active_ids = self._active_ids()
        approvals = self.ledger.approval_state.approvals
        approved = [
            pid for pid in active_ids if approvals.get(pid) == ApprovalDecision.APPROVED
        ]
        pending = [
            pid for pid in active_ids if approvals.get(pid) == ApprovalDecision.PENDING
        ]
        disputed = [
            pid for pid in active_ids if approvals.get(pid) == ApprovalDecision.DISPUTED
        ]
        return {
            "version": self.ledger.approval_state.version,
            "state": self.ledger.approval_state.workflow_state.value,
            "approved_count": len(approved),
            "total_active": len(active_ids),
            "pending_members": pending,
            "disputed_members": disputed,
            "can_lock": self.can_lock(),
        }

    def get_audit_log(self) -> list[AuditEntry]:
        """Return a copy of the Audit Log entries."""
        return list(self.ledger.approval_state.audit_log)
