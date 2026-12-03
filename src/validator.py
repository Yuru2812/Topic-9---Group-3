"""Input validation module for Topic 9.

Phụ trách chính: M04 - Nguyễn Diệp Vĩnh Khang (nhánh feature/m04-input-validator).
Nhiệm vụ: Kiểm tra chứng từ từ group chat và phát hiện giao dịch thiếu thông tin.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass

from src.models import DiscountRule, LineItem, SplitType, Transaction, TripLedger, TxStatus, TxType


@dataclass
class ValidationIssue:
    tx_id: str
    severity: str  # "ERROR" | "NEEDS_CLARIFICATION"
    message: str


def validate_transaction(
    tx: Transaction, participant_ids: set[str]
) -> list[ValidationIssue]:
    """Return all row-level issues without changing the transaction."""
    issues = []

    # Transaction.from_dict converts JSON null to the string "None".
    if not _has_text(tx.proof_ref) or tx.proof_ref.strip().casefold() in {"none", "null"}:
        issues.append(ValidationIssue(tx.tx_id, "NEEDS_CLARIFICATION", "Thiếu mã chứng từ (proof_ref)."))
    elif tx.status == TxStatus.NEEDS_CLARIFICATION:
        issues.append(ValidationIssue(tx.tx_id, "NEEDS_CLARIFICATION", "Giao dịch đang chờ xác nhận."))

    if not _has_text(tx.tx_id):
        issues.append(ValidationIssue(tx.tx_id, "ERROR", "Thiếu mã giao dịch (tx_id)."))
    if not _is_integer(tx.gross_amount, minimum=1):
        issues.append(ValidationIssue(tx.tx_id, "ERROR", "gross_amount phải là số nguyên dương."))
    if not _is_integer(tx.discount_amount) or (
        _is_integer(tx.gross_amount) and tx.discount_amount > tx.gross_amount
    ):
        issues.append(ValidationIssue(tx.tx_id, "ERROR", "discount_amount phải từ 0 đến gross_amount."))

    if tx.tx_type == TxType.EXPENSE:
        if not _has_text(tx.payer_id) or tx.payer_id not in participant_ids:
            issues.append(ValidationIssue(tx.tx_id, "ERROR", "payer_id phải là thành viên đang tham gia."))
        if tx.discount_rule not in (DiscountRule.PROPORTIONAL, DiscountRule.EQUAL):
            issues.append(ValidationIssue(tx.tx_id, "ERROR", "discount_rule không hợp lệ."))
        issues.extend(_validate_line_items(tx, participant_ids))
    elif tx.tx_type == TxType.REFUND:
        if not _has_text(tx.refund_recipient_id) or tx.refund_recipient_id not in participant_ids:
            issues.append(ValidationIssue(tx.tx_id, "ERROR", "refund_recipient_id phải là thành viên đang tham gia."))
        if not _has_text(tx.parent_tx_id):
            issues.append(ValidationIssue(tx.tx_id, "ERROR", "REFUND cần parent_tx_id của khoản chi gốc."))
        if tx.line_items or tx.discount_amount != 0:
            issues.append(ValidationIssue(tx.tx_id, "ERROR", "Ghi dòng chi phí và giảm giá trên khoản chi gốc."))
    else:
        issues.append(ValidationIssue(tx.tx_id, "ERROR", "tx_type phải là EXPENSE hoặc REFUND."))

    return issues


def validate_ledger(ledger: TripLedger) -> list[ValidationIssue]:
    """Check the active roster, each transaction and links between expenses and refunds."""
    issues = []
    active_ids = {pid for pid in ledger.active_participant_ids() if _has_text(pid)}
    if not active_ids:
        issues.append(ValidationIssue("", "ERROR", "Cần ít nhất một thành viên đang tham gia."))

    roster_ids = [person.participant_id for person in ledger.participants]
    if any(not _has_text(pid) for pid in roster_ids):
        issues.append(ValidationIssue("", "ERROR", "Có thành viên thiếu participant_id."))
    for pid, count in Counter(pid for pid in roster_ids if _has_text(pid)).items():
        if count > 1:
            issues.append(ValidationIssue("", "ERROR", f"Trùng participant_id: {pid}."))

    transactions_by_id = defaultdict(list)
    for tx in ledger.transactions:
        issues.extend(validate_transaction(tx, active_ids))
        if _has_text(tx.tx_id):
            transactions_by_id[tx.tx_id].append(tx)
    for tx_id, transactions in transactions_by_id.items():
        if len(transactions) > 1:
            issues.append(ValidationIssue(tx_id, "ERROR", "Trùng tx_id trong sổ giao dịch."))

    refunds_by_parent = defaultdict(list)
    for tx in ledger.transactions:
        if tx.tx_type != TxType.REFUND or not _has_text(tx.parent_tx_id):
            continue
        parents = transactions_by_id.get(tx.parent_tx_id, [])
        if len(parents) != 1 or parents[0].tx_type != TxType.EXPENSE:
            issues.append(ValidationIssue(tx.tx_id, "ERROR", "parent_tx_id phải trỏ tới đúng một EXPENSE."))
        elif _is_integer(tx.gross_amount, minimum=1):
            refunds_by_parent[tx.parent_tx_id].append(tx)

    for parent_id, refunds in refunds_by_parent.items():
        parent = transactions_by_id[parent_id][0]
        if not (_is_integer(parent.gross_amount, minimum=1) and _is_integer(parent.discount_amount)):
            continue
        paid = parent.gross_amount - parent.discount_amount
        if paid >= 0 and sum(refund.gross_amount for refund in refunds) > paid:
            for refund in refunds:
                issues.append(ValidationIssue(refund.tx_id, "ERROR", f"Tổng tiền hoàn của {parent_id} vượt số tiền đã trả."))

    return issues


def _has_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_integer(value: object, minimum: int = 0) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def _validate_line_items(tx: Transaction, participant_ids: set[str]) -> list[ValidationIssue]:
    if not tx.line_items:
        return [ValidationIssue(tx.tx_id, "ERROR", "EXPENSE cần ít nhất một dòng chi phí (line_items).")]

    issues = []
    amounts = []
    for item in tx.line_items:
        if not isinstance(item, LineItem):
            issues.append(ValidationIssue(tx.tx_id, "ERROR", "line_items chứa dòng sai định dạng."))
            continue
        if _is_integer(item.amount):
            amounts.append(item.amount)
        else:
            issues.append(ValidationIssue(tx.tx_id, "ERROR", f"{item.item_id}: amount phải là số nguyên không âm."))

        weight_error = _check_weights(item, participant_ids)
        if weight_error:
            issues.append(ValidationIssue(tx.tx_id, "ERROR", f"{item.item_id}: {weight_error}"))

    if len(amounts) == len(tx.line_items) and _is_integer(tx.gross_amount) and sum(amounts) != tx.gross_amount:
        issues.append(ValidationIssue(tx.tx_id, "ERROR", "Tổng tiền của line_items phải bằng gross_amount trước giảm."))
    return issues


def _check_weights(item: LineItem, participant_ids: set[str]) -> str:
    if item.split_type not in (SplitType.WEIGHTED, SplitType.SHARED, SplitType.INDIVIDUAL):
        return "split_type không hợp lệ."
    weights = item.weights_map
    if not isinstance(weights, dict) or not weights:
        return "weights_map cần ít nhất một người hưởng."
    if weights.keys() - participant_ids:
        return "weights_map chứa người ngoài danh sách đang tham gia."
    if any(not _is_integer(weight) for weight in weights.values()):
        return "Trọng số phải là số nguyên không âm."

    positive = [weight for weight in weights.values() if weight > 0]
    if not positive:
        return "Cần ít nhất một trọng số dương."
    if item.split_type == SplitType.INDIVIDUAL and len(positive) != 1:
        return "Món riêng cần đúng một người có trọng số dương."
    if item.split_type == SplitType.SHARED and len(set(positive)) != 1:
        return "Món chung chia đều cần các trọng số dương bằng nhau."
    return ""
