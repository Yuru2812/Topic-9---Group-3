"""Frozen Data Contract (Abstraction Layer) for Topic 9: Settling Shared Trip Expenses.

Định nghĩa 5 thực thể cốt lõi đã thống nhất cho Nhóm 3:
1. Participant
2. Transaction (EXPENSE / REFUND)
3. LineItem (WEIGHTED / SHARED / INDIVIDUAL)
4. Allocation (kết quả phân bổ từng người trên từng giao dịch)
5. ApprovalState & AuditEntry (Cổng đồng thuận + nhật ký kiểm toán)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import json
from pathlib import Path
from typing import Any


class TxType(str, Enum):
    EXPENSE = "EXPENSE"
    REFUND = "REFUND"


class TxStatus(str, Enum):
    VALID = "VALID"
    NEEDS_CLARIFICATION = "NEEDS_CLARIFICATION"


class SplitType(str, Enum):
    WEIGHTED = "WEIGHTED"
    SHARED = "SHARED"
    INDIVIDUAL = "INDIVIDUAL"


class DiscountRule(str, Enum):
    PROPORTIONAL = "PROPORTIONAL"
    EQUAL = "EQUAL"


class WorkflowState(str, Enum):
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    DISPUTED = "DISPUTED"
    LOCKED = "LOCKED"
    SETTLED = "SETTLED"


class ApprovalDecision(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    DISPUTED = "DISPUTED"


@dataclass
class Participant:
    participant_id: str
    name: str
    active: bool = True

    @classmethod
    def from_dict(cls, data: dict[str, Any] | str) -> "Participant":
        if isinstance(data, str):
            return cls(participant_id=data, name=data, active=True)
        return cls(
            participant_id=str(data["participant_id"]),
            name=str(data.get("name", data["participant_id"])),
            active=bool(data.get("active", True)),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "participant_id": self.participant_id,
            "name": self.name,
            "active": self.active,
        }


@dataclass
class LineItem:
    item_id: str
    item_name: str
    amount: int
    split_type: SplitType = SplitType.SHARED
    weights_map: dict[str, int] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LineItem":
        return cls(
            item_id=str(data["item_id"]),
            item_name=str(data["item_name"]),
            amount=int(data["amount"]),
            split_type=SplitType(data.get("split_type", SplitType.SHARED.value)),
            weights_map={str(k): int(v) for k, v in data.get("weights_map", {}).items()},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "item_id": self.item_id,
            "item_name": self.item_name,
            "amount": self.amount,
            "split_type": self.split_type.value,
            "weights_map": dict(self.weights_map),
        }


@dataclass
class Transaction:
    tx_id: str
    tx_type: TxType
    title: str
    gross_amount: int
    proof_ref: str = ""
    status: TxStatus = TxStatus.VALID
    payer_id: str | None = None
    refund_recipient_id: str | None = None
    parent_tx_id: str | None = None
    discount_amount: int = 0
    discount_rule: DiscountRule = DiscountRule.PROPORTIONAL
    line_items: list[LineItem] = field(default_factory=list)
    notes: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaction":
        return cls(
            tx_id=str(data["tx_id"]),
            tx_type=TxType(data["tx_type"]),
            title=str(data["title"]),
            gross_amount=int(data["gross_amount"]),
            proof_ref=str(data.get("proof_ref", "")),
            status=TxStatus(data.get("status", TxStatus.VALID.value)),
            payer_id=data.get("payer_id"),
            refund_recipient_id=data.get("refund_recipient_id"),
            parent_tx_id=data.get("parent_tx_id"),
            discount_amount=int(data.get("discount_amount", 0)),
            discount_rule=DiscountRule(
                data.get("discount_rule", DiscountRule.PROPORTIONAL.value)
            ),
            line_items=[LineItem.from_dict(li) for li in data.get("line_items", [])],
            notes=str(data.get("notes", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "tx_id": self.tx_id,
            "tx_type": self.tx_type.value,
            "title": self.title,
            "gross_amount": self.gross_amount,
            "proof_ref": self.proof_ref,
            "status": self.status.value,
            "payer_id": self.payer_id,
            "refund_recipient_id": self.refund_recipient_id,
            "parent_tx_id": self.parent_tx_id,
            "discount_amount": self.discount_amount,
            "discount_rule": self.discount_rule.value,
            "line_items": [li.to_dict() for li in self.line_items],
            "notes": self.notes,
        }


@dataclass
class Allocation:
    tx_id: str
    participant_id: str
    gross_share: int
    discount_share: int
    net_share: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Allocation":
        return cls(
            tx_id=str(data["tx_id"]),
            participant_id=str(data["participant_id"]),
            gross_share=int(data["gross_share"]),
            discount_share=int(data["discount_share"]),
            net_share=int(data["net_share"]),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "tx_id": self.tx_id,
            "participant_id": self.participant_id,
            "gross_share": self.gross_share,
            "discount_share": self.discount_share,
            "net_share": self.net_share,
        }


@dataclass
class Transfer:
    from_participant: str
    to_participant: str
    amount: int
    paid: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transfer":
        return cls(
            from_participant=str(data["from_participant"]),
            to_participant=str(data["to_participant"]),
            amount=int(data["amount"]),
            paid=bool(data.get("paid", False)),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "from_participant": self.from_participant,
            "to_participant": self.to_participant,
            "amount": self.amount,
            "paid": self.paid,
        }


@dataclass
class AuditEntry:
    timestamp: str
    version: int
    actor: str
    action: str
    reason: str = ""
    details: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AuditEntry":
        return cls(
            timestamp=str(data["timestamp"]),
            version=int(data["version"]),
            actor=str(data["actor"]),
            action=str(data["action"]),
            reason=str(data.get("reason", "")),
            details=str(data.get("details", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "version": self.version,
            "actor": self.actor,
            "action": self.action,
            "reason": self.reason,
            "details": self.details,
        }


@dataclass
class ApprovalState:
    version: int = 1
    workflow_state: WorkflowState = WorkflowState.DRAFT
    approvals: dict[str, ApprovalDecision] = field(default_factory=dict)
    audit_log: list[AuditEntry] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ApprovalState":
        return cls(
            version=int(data.get("version", 1)),
            workflow_state=WorkflowState(
                data.get("workflow_state", WorkflowState.DRAFT.value)
            ),
            approvals={
                str(k): ApprovalDecision(v)
                for k, v in data.get("approvals", {}).items()
            },
            audit_log=[AuditEntry.from_dict(e) for e in data.get("audit_log", [])],
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "workflow_state": self.workflow_state.value,
            "approvals": {k: v.value for k, v in self.approvals.items()},
            "audit_log": [e.to_dict() for e in self.audit_log],
        }


@dataclass
class TripLedger:
    trip_name: str
    currency: str = "VND"
    participants: list[Participant] = field(default_factory=list)
    transactions: list[Transaction] = field(default_factory=list)
    transfers: list[Transfer] = field(default_factory=list)
    approval_state: ApprovalState = field(default_factory=ApprovalState)

    def active_participant_ids(self) -> list[str]:
        return [p.participant_id for p in self.participants if p.active]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TripLedger":
        participants = [Participant.from_dict(p) for p in data.get("participants", [])]
        approval_raw = data.get("approval_state")
        if approval_raw:
            approval_state = ApprovalState.from_dict(approval_raw)
        else:
            approval_state = ApprovalState(
                approvals={
                    p.participant_id: ApprovalDecision.PENDING
                    for p in participants
                    if p.active
                }
            )
        return cls(
            trip_name=str(data.get("trip_name", "Shared Trip")),
            currency=str(data.get("currency", "VND")),
            participants=participants,
            transactions=[Transaction.from_dict(t) for t in data.get("transactions", [])],
            transfers=[Transfer.from_dict(tr) for tr in data.get("transfers", [])],
            approval_state=approval_state,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "trip_name": self.trip_name,
            "currency": self.currency,
            "participants": [p.to_dict() for p in self.participants],
            "transactions": [t.to_dict() for t in self.transactions],
            "transfers": [tr.to_dict() for tr in self.transfers],
            "approval_state": self.approval_state.to_dict(),
        }


def load_ledger_from_json(path: str | Path) -> TripLedger:
    """Load a TripLedger from a UTF-8 JSON file."""
    with Path(path).open("r", encoding="utf-8") as handle:
        raw = json.load(handle)
    return TripLedger.from_dict(raw)


def save_ledger_to_json(ledger: TripLedger, path: str | Path) -> None:
    """Persist a TripLedger to a UTF-8 JSON file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        json.dump(ledger.to_dict(), handle, ensure_ascii=False, indent=2)
