"""Frozen Data Contract (Abstraction Layer) for Topic 9: Settling Shared Trip Expenses.

Course: CSC10014 - Computational Thinking (Group 3)
Module: src/models.py
Owner: M05 - Truong Cam Tu Nga (MSSV: 25127427), aligned with Group 3 repo contract (M01 - Binh)

Định nghĩa 5 thực thể cốt lõi đã thống nhất cho Nhóm 3:
1. Participant
2. Transaction (EXPENSE / REFUND)
3. LineItem (WEIGHTED / SHARED / INDIVIDUAL)
4. Allocation (kết quả phân bổ từng người trên từng giao dịch)
5. ApprovalState & AuditEntry (Cổng đồng thuận + nhật ký kiểm toán bất biến)

Design boundary:
- src/models.py enforces single-entity structural invariants (strict types,
  non-negative integer VND amounts, non-empty required strings, strict booleans,
  frozen AuditEntry, duplicate ID detection after trimming whitespace across
  weights_map / approvals / participants / transactions / line_items, and O1
  safeguard setting incomplete Transactions to TxStatus.NEEDS_CLARIFICATION).
- Cross-entity business rules (payer_id / refund_recipient_id / weights_map keys
  existing in participants, parent_tx_id pointing to a valid EXPENSE,
  sum(line_items.amount) == gross_amount, total refunds <= net expense)
  belong in src/validator.py (M04 - Khang).
- State transitions, version bumps, approval resets, and audit logging on edits
  belong in src/workflow_controller.py (M01 - Binh).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import json
from pathlib import Path
from typing import Any, Mapping


# =============================================================================
# Enums (aligned with Group 3 frozen contract)
# =============================================================================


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


# =============================================================================
# Validation Helpers
# =============================================================================


def _parse_enum(enum_cls: type[Enum], value: Any, default: Enum | None = None) -> Any:
    """Parse an Enum value tolerating case/spacing differences."""
    if value is None:
        if default is not None:
            return default
        raise ValueError(f"Missing value for {enum_cls.__name__}.")
    if isinstance(value, enum_cls):
        return value
    raw = str(value).strip()
    for member in enum_cls:
        if raw.lower() == str(member.value).lower() or raw.lower() == member.name.lower():
            return member
    valid = [m.value for m in enum_cls]
    raise ValueError(
        f"Invalid value '{value}' for {enum_cls.__name__}. Expected one of {valid}."
    )


def _ensure_int_vnd(value: Any, field_name: str, *, allow_negative: bool = False) -> int:
    """Ensure monetary/weight/version values are strict integer (no bool, no float drift)."""
    if isinstance(value, bool):
        raise TypeError(f"'{field_name}' must be an integer (VND), not bool.")
    if isinstance(value, int):
        result = value
    elif isinstance(value, float):
        if value.is_integer():
            result = int(value)
        else:
            raise ValueError(
                f"'{field_name}' must be an integer VND amount, got float {value}."
            )
    else:
        raise TypeError(
            f"'{field_name}' must be an integer (VND), got {type(value).__name__}."
        )

    if not allow_negative and result < 0:
        raise ValueError(f"'{field_name}' cannot be negative, got {result}.")
    return result


def _ensure_bool(value: Any, field_name: str) -> bool:
    """Ensure boolean fields reject truthy strings like 'false' or integers."""
    if not isinstance(value, bool):
        raise TypeError(
            f"'{field_name}' must be a boolean, got {type(value).__name__} ({value!r})."
        )
    return value


def _ensure_non_empty_str(value: Any, field_name: str) -> str:
    """Ensure required string fields are non-empty after stripping whitespace."""
    if value is None:
        raise ValueError(f"'{field_name}' cannot be None or empty.")
    cleaned = str(value).strip()
    if not cleaned:
        raise ValueError(f"'{field_name}' cannot be empty.")
    return cleaned


def _normalize_weights_map(
    raw_weights: Mapping[Any, Any],
    *,
    item_id: str,
    item_name: str = "",
) -> dict[str, int]:
    """Normalize weights_map keys and reject duplicate IDs after trimming whitespace.

    Prevents silent overwrite (e.g. {'An': 2, ' An ': 1}) from altering balances.
    """
    if not isinstance(raw_weights, Mapping):
        raise TypeError(
            f"LineItem '{item_id}': 'weights_map' must be a mapping of participant_id -> int weight."
        )

    cleaned_weights: dict[str, int] = {}
    seen_raw_keys: dict[str, Any] = {}
    item_label = f"LineItem '{item_id}' ({item_name})" if item_name else f"LineItem '{item_id}'"

    for raw_pid, raw_weight in raw_weights.items():
        clean_pid = _ensure_non_empty_str(raw_pid, "weights_map key")
        parsed_weight = _ensure_int_vnd(
            raw_weight, f"weights_map[{raw_pid!r}]", allow_negative=False
        )
        if clean_pid in cleaned_weights:
            prev_raw = seen_raw_keys[clean_pid]
            prev_weight = cleaned_weights[clean_pid]
            raise ValueError(
                f"{item_label}: duplicate participant ID '{clean_pid}' after trimming whitespace "
                f"(keys {prev_raw!r}: {prev_weight} vs {raw_pid!r}: {parsed_weight}). "
                f"Please confirm the intended weight."
            )
        cleaned_weights[clean_pid] = parsed_weight
        seen_raw_keys[clean_pid] = raw_pid

    return cleaned_weights


def _normalize_approvals_map(
    raw_approvals: Mapping[Any, Any],
) -> dict[str, ApprovalDecision]:
    """Normalize approval keys and reject duplicate participant IDs after trimming whitespace."""
    if not isinstance(raw_approvals, Mapping):
        raise TypeError("'approvals' must be a mapping of participant_id -> ApprovalDecision.")

    cleaned: dict[str, ApprovalDecision] = {}
    seen_raw_keys: dict[str, Any] = {}

    for raw_pid, raw_decision in raw_approvals.items():
        clean_pid = _ensure_non_empty_str(raw_pid, "approvals key")
        decision = _parse_enum(
            ApprovalDecision, raw_decision, default=ApprovalDecision.PENDING
        )
        if clean_pid in cleaned:
            prev_raw = seen_raw_keys[clean_pid]
            prev_decision = cleaned[clean_pid].value
            raise ValueError(
                f"ApprovalState: duplicate participant ID '{clean_pid}' after trimming whitespace "
                f"(keys {prev_raw!r}: '{prev_decision}' vs {raw_pid!r}: '{decision.value}')."
            )
        cleaned[clean_pid] = decision
        seen_raw_keys[clean_pid] = raw_pid

    return cleaned


# =============================================================================
# Entity 1: Participant
# =============================================================================


@dataclass
class Participant:
    participant_id: str
    name: str
    active: bool = True

    def __post_init__(self) -> None:
        self.participant_id = _ensure_non_empty_str(self.participant_id, "participant_id")
        self.name = str(self.name).strip() or self.participant_id
        self.active = _ensure_bool(self.active, "active")

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | str) -> "Participant":
        if isinstance(data, str):
            pid = _ensure_non_empty_str(data, "participant_id")
            return cls(participant_id=pid, name=pid, active=True)
        pid = _ensure_non_empty_str(data.get("participant_id"), "participant_id")
        raw_active = data.get("active", True)
        active = _ensure_bool(raw_active, "active")
        raw_name = data.get("name")
        name = pid if raw_name is None else (str(raw_name).strip() or pid)
        return cls(participant_id=pid, name=name, active=active)

    def to_dict(self) -> dict[str, Any]:
        return {
            "participant_id": self.participant_id,
            "name": self.name,
            "active": self.active,
        }


# =============================================================================
# Entity 3: LineItem
# =============================================================================


@dataclass
class LineItem:
    item_id: str
    item_name: str
    amount: int
    split_type: SplitType = SplitType.SHARED
    weights_map: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.item_id = _ensure_non_empty_str(self.item_id, "item_id")
        self.item_name = _ensure_non_empty_str(self.item_name, "item_name")
        self.amount = _ensure_int_vnd(self.amount, "amount", allow_negative=False)
        self.split_type = _parse_enum(SplitType, self.split_type, default=SplitType.SHARED)

        if not self.weights_map:
            raise ValueError(f"LineItem '{self.item_id}': weights_map cannot be empty.")

        self.weights_map = _normalize_weights_map(
            self.weights_map, item_id=self.item_id, item_name=self.item_name
        )

        if self.total_weight <= 0:
            raise ValueError(
                f"LineItem '{self.item_id}': total weight must be greater than zero."
            )

        positive_weights = [w for w in self.weights_map.values() if w > 0]
        if self.split_type == SplitType.INDIVIDUAL and len(positive_weights) != 1:
            raise ValueError(
                f"LineItem '{self.item_id}': INDIVIDUAL split must have exactly 1 "
                f"beneficiary with positive weight, got {len(positive_weights)}."
            )
        if self.split_type == SplitType.SHARED and len(set(positive_weights)) > 1:
            raise ValueError(
                f"LineItem '{self.item_id}': SHARED split requires equal positive "
                f"weights for all beneficiaries, got {self.weights_map}."
            )

    @property
    def total_weight(self) -> int:
        return sum(self.weights_map.values())

    @property
    def beneficiaries(self) -> list[str]:
        return [pid for pid, weight in self.weights_map.items() if weight > 0]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "LineItem":
        item_id = _ensure_non_empty_str(data.get("item_id"), "item_id")
        item_name = _ensure_non_empty_str(data.get("item_name"), "item_name")
        raw_weights = data.get("weights_map", {})
        cleaned_weights = _normalize_weights_map(
            raw_weights, item_id=item_id, item_name=item_name
        )
        return cls(
            item_id=item_id,
            item_name=item_name,
            amount=_ensure_int_vnd(data["amount"], "amount", allow_negative=False),
            split_type=_parse_enum(
                SplitType, data.get("split_type"), default=SplitType.SHARED
            ),
            weights_map=cleaned_weights,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "item_id": self.item_id,
            "item_name": self.item_name,
            "amount": self.amount,
            "split_type": self.split_type.value,
            "weights_map": dict(self.weights_map),
        }


# =============================================================================
# Entity 2: Transaction
# =============================================================================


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

    def __post_init__(self) -> None:
        self.tx_id = _ensure_non_empty_str(self.tx_id, "tx_id")
        self.tx_type = _parse_enum(TxType, self.tx_type)
        self.title = _ensure_non_empty_str(self.title, "title")
        self.gross_amount = _ensure_int_vnd(
            self.gross_amount, "gross_amount", allow_negative=False
        )
        self.discount_amount = _ensure_int_vnd(
            self.discount_amount, "discount_amount", allow_negative=False
        )
        if self.discount_amount > self.gross_amount:
            raise ValueError(
                f"Transaction '{self.tx_id}': discount_amount ({self.discount_amount}) "
                f"cannot exceed gross_amount ({self.gross_amount})."
            )
        if self.tx_type == TxType.REFUND and self.discount_amount != 0:
            raise ValueError(
                f"Transaction '{self.tx_id}': REFUND cannot have non-zero discount_amount."
            )

        seen_item_ids: set[str] = set()
        for li in self.line_items:
            if li.item_id in seen_item_ids:
                raise ValueError(
                    f"Transaction '{self.tx_id}': duplicate line item ID '{li.item_id}' "
                    f"after trimming whitespace."
                )
            seen_item_ids.add(li.item_id)

        self.proof_ref = "" if self.proof_ref is None else str(self.proof_ref).strip()
        self.status = _parse_enum(TxStatus, self.status, default=TxStatus.VALID)
        self.discount_rule = _parse_enum(
            DiscountRule, self.discount_rule, default=DiscountRule.PROPORTIONAL
        )

        if self.payer_id is not None:
            self.payer_id = str(self.payer_id).strip() or None
        if self.refund_recipient_id is not None:
            self.refund_recipient_id = str(self.refund_recipient_id).strip() or None
        if self.parent_tx_id is not None:
            self.parent_tx_id = str(self.parent_tx_id).strip() or None
        self.notes = "" if self.notes is None else str(self.notes).strip()

        # Objective O1 safeguard: incomplete transactions cannot remain VALID
        if self.missing_required_fields:
            self.status = TxStatus.NEEDS_CLARIFICATION

    @property
    def missing_required_fields(self) -> list[str]:
        """Single-transaction fields missing for O1 compliance."""
        missing: list[str] = []
        if not self.proof_ref:
            missing.append("proof_ref")
        if self.tx_type == TxType.EXPENSE and not self.payer_id:
            missing.append("payer_id")
        if self.tx_type == TxType.REFUND:
            if not self.refund_recipient_id:
                missing.append("refund_recipient_id")
            if not self.parent_tx_id:
                missing.append("parent_tx_id")
        return missing

    @property
    def effective_paid(self) -> int:
        """Actual cash outflow paid by payer_id after bill discount (EXPENSE only)."""
        if self.tx_type == TxType.EXPENSE:
            return self.gross_amount - self.discount_amount
        return 0

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Transaction":
        raw_proof = data.get("proof_ref", "")
        raw_notes = data.get("notes", "")
        return cls(
            tx_id=_ensure_non_empty_str(data.get("tx_id"), "tx_id"),
            tx_type=_parse_enum(TxType, data["tx_type"]),
            title=_ensure_non_empty_str(data.get("title"), "title"),
            gross_amount=_ensure_int_vnd(
                data["gross_amount"], "gross_amount", allow_negative=False
            ),
            proof_ref="" if raw_proof is None else str(raw_proof),
            status=_parse_enum(TxStatus, data.get("status"), default=TxStatus.VALID),
            payer_id=data.get("payer_id"),
            refund_recipient_id=data.get("refund_recipient_id"),
            parent_tx_id=data.get("parent_tx_id"),
            discount_amount=_ensure_int_vnd(
                data.get("discount_amount", 0), "discount_amount", allow_negative=False
            ),
            discount_rule=_parse_enum(
                DiscountRule, data.get("discount_rule"), default=DiscountRule.PROPORTIONAL
            ),
            line_items=[LineItem.from_dict(li) for li in data.get("line_items", [])],
            notes="" if raw_notes is None else str(raw_notes),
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


# =============================================================================
# Entity 4: Allocation & Transfer
# =============================================================================


@dataclass
class Allocation:
    tx_id: str
    participant_id: str
    gross_share: int
    discount_share: int
    net_share: int

    def __post_init__(self) -> None:
        self.tx_id = _ensure_non_empty_str(self.tx_id, "tx_id")
        self.participant_id = _ensure_non_empty_str(self.participant_id, "participant_id")
        # Allow negative gross_share/net_share only for edge cases (e.g., refund > expense)
        self.gross_share = _ensure_int_vnd(
            self.gross_share, "gross_share", allow_negative=True
        )
        self.discount_share = _ensure_int_vnd(
            self.discount_share, "discount_share", allow_negative=False
        )
        self.net_share = _ensure_int_vnd(
            self.net_share, "net_share", allow_negative=True
        )

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Allocation":
        return cls(
            tx_id=_ensure_non_empty_str(data.get("tx_id"), "tx_id"),
            participant_id=_ensure_non_empty_str(
                data.get("participant_id"), "participant_id"
            ),
            gross_share=_ensure_int_vnd(
                data["gross_share"], "gross_share", allow_negative=True
            ),
            discount_share=_ensure_int_vnd(
                data["discount_share"], "discount_share", allow_negative=False
            ),
            net_share=_ensure_int_vnd(
                data["net_share"], "net_share", allow_negative=True
            ),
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

    def __post_init__(self) -> None:
        self.from_participant = _ensure_non_empty_str(
            self.from_participant, "from_participant"
        )
        self.to_participant = _ensure_non_empty_str(
            self.to_participant, "to_participant"
        )
        if self.from_participant == self.to_participant:
            raise ValueError(
                f"Transfer cannot have identical from_participant and to_participant "
                f"('{self.from_participant}')."
            )
        self.amount = _ensure_int_vnd(self.amount, "amount", allow_negative=False)
        if self.amount <= 0:
            raise ValueError(
                f"Transfer amount must be greater than zero, got {self.amount}."
            )
        self.paid = _ensure_bool(self.paid, "paid")

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Transfer":
        return cls(
            from_participant=_ensure_non_empty_str(
                data.get("from_participant"), "from_participant"
            ),
            to_participant=_ensure_non_empty_str(
                data.get("to_participant"), "to_participant"
            ),
            amount=_ensure_int_vnd(data["amount"], "amount", allow_negative=False),
            paid=_ensure_bool(data.get("paid", False), "paid"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "from_participant": self.from_participant,
            "to_participant": self.to_participant,
            "amount": self.amount,
            "paid": self.paid,
        }


# =============================================================================
# Entity 5: AuditEntry (immutable) & ApprovalState
# =============================================================================


@dataclass(frozen=True)
class AuditEntry:
    """Single immutable audit trail entry for workflow actions and disputes."""

    timestamp: str
    version: int
    actor: str
    action: str
    reason: str = ""
    details: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "timestamp", _ensure_non_empty_str(self.timestamp, "timestamp")
        )
        v = _ensure_int_vnd(self.version, "version", allow_negative=False)
        if v <= 0:
            raise ValueError(f"'version' must be greater than zero, got {v}.")
        object.__setattr__(self, "version", v)
        object.__setattr__(self, "actor", _ensure_non_empty_str(self.actor, "actor"))
        object.__setattr__(self, "action", _ensure_non_empty_str(self.action, "action"))
        object.__setattr__(
            self, "reason", "" if self.reason is None else str(self.reason).strip()
        )
        object.__setattr__(
            self, "details", "" if self.details is None else str(self.details).strip()
        )

    @classmethod
    def now(
        cls,
        version: int,
        actor: str,
        action: str,
        reason: str = "",
        details: str = "",
    ) -> "AuditEntry":
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        return cls(
            timestamp=ts,
            version=version,
            actor=actor,
            action=action,
            reason=reason,
            details=details,
        )

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "AuditEntry":
        return cls(
            timestamp=_ensure_non_empty_str(data.get("timestamp"), "timestamp"),
            version=_ensure_int_vnd(data["version"], "version", allow_negative=False),
            actor=_ensure_non_empty_str(data.get("actor"), "actor"),
            action=_ensure_non_empty_str(data.get("action"), "action"),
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

    def __post_init__(self) -> None:
        self.version = _ensure_int_vnd(self.version, "version", allow_negative=False)
        if self.version <= 0:
            raise ValueError(f"'version' must be greater than zero, got {self.version}.")
        self.workflow_state = _parse_enum(
            WorkflowState, self.workflow_state, default=WorkflowState.DRAFT
        )
        self.approvals = _normalize_approvals_map(self.approvals)

    @property
    def is_locked_or_settled(self) -> bool:
        """True only when Agreement Gate has been passed (LOCKED or SETTLED)."""
        return self.workflow_state in (WorkflowState.LOCKED, WorkflowState.SETTLED)

    def reset_approvals(self, participant_ids: list[str]) -> None:
        """Reset all participant decisions to PENDING (called after edits/new version)."""
        self.approvals = {pid: ApprovalDecision.PENDING for pid in participant_ids}

    def all_approved(self, participant_ids: list[str]) -> bool:
        """Return True iff every active participant approved the current version."""
        if not participant_ids:
            return False
        return all(
            self.approvals.get(pid) == ApprovalDecision.APPROVED
            for pid in participant_ids
        )

    def has_dispute(self) -> bool:
        return any(
            decision == ApprovalDecision.DISPUTED
            for decision in self.approvals.values()
        )

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ApprovalState":
        raw_approvals = data.get("approvals", {})
        cleaned_approvals = _normalize_approvals_map(raw_approvals)
        return cls(
            version=_ensure_int_vnd(
                data.get("version", 1), "version", allow_negative=False
            ),
            workflow_state=_parse_enum(
                WorkflowState, data.get("workflow_state"), default=WorkflowState.DRAFT
            ),
            approvals=cleaned_approvals,
            audit_log=[AuditEntry.from_dict(e) for e in data.get("audit_log", [])],
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "workflow_state": self.workflow_state.value,
            "approvals": {k: v.value for k, v in self.approvals.items()},
            "audit_log": [e.to_dict() for e in self.audit_log],
        }


# =============================================================================
# Top-level Container: TripLedger & JSON I/O helpers
# =============================================================================


@dataclass
class TripLedger:
    trip_name: str = "Shared Trip"
    currency: str = "VND"
    participants: list[Participant] = field(default_factory=list)
    transactions: list[Transaction] = field(default_factory=list)
    transfers: list[Transfer] = field(default_factory=list)
    approval_state: ApprovalState = field(default_factory=ApprovalState)

    def __post_init__(self) -> None:
        self.trip_name = _ensure_non_empty_str(self.trip_name, "trip_name")
        self.currency = _ensure_non_empty_str(self.currency, "currency")

        seen_pids: set[str] = set()
        for p in self.participants:
            if p.participant_id in seen_pids:
                raise ValueError(
                    f"Duplicate participant_id detected after trimming whitespace: '{p.participant_id}'."
                )
            seen_pids.add(p.participant_id)

        seen_tx_ids: set[str] = set()
        for tx in self.transactions:
            if tx.tx_id in seen_tx_ids:
                raise ValueError(
                    f"Duplicate tx_id detected after trimming whitespace: '{tx.tx_id}'."
                )
            seen_tx_ids.add(tx.tx_id)

        if self.participants and not self.approval_state.approvals:
            self.approval_state.reset_approvals(self.active_participant_ids())

    def active_participant_ids(self) -> list[str]:
        return [p.participant_id for p in self.participants if p.active]

    def is_locked_or_settled(self) -> bool:
        """Return True iff the ledger has passed the Agreement Gate (LOCKED / SETTLED)."""
        return self.approval_state.is_locked_or_settled

    def visible_transfers(self) -> list[Transfer]:
        """Return settlement transfers only when ledger is LOCKED or SETTLED."""
        if not self.is_locked_or_settled():
            return []
        return list(self.transfers)

    def get_participant(self, participant_id: str) -> Participant | None:
        for p in self.participants:
            if p.participant_id == participant_id:
                return p
        return None

    def get_transaction(self, tx_id: str) -> Transaction | None:
        for tx in self.transactions:
            if tx.tx_id == tx_id:
                return tx
        return None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "TripLedger":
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
            transactions=[
                Transaction.from_dict(t) for t in data.get("transactions", [])
            ],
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