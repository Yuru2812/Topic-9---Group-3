"""Input validation module for Topic 9.

Phụ trách chính: M04 - Nguyễn Diệp Vĩnh Khang (nhánh feature/m04-input-validator).
Nhiệm vụ: Kiểm tra chứng từ từ group chat và phát hiện giao dịch thiếu thông tin.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.models import Transaction, TripLedger


@dataclass
class ValidationIssue:
    tx_id: str
    severity: str  # "ERROR" | "NEEDS_CLARIFICATION"
    message: str


def validate_transaction(
    tx: Transaction, participant_ids: set[str]
) -> list[ValidationIssue]:
    """Validate a single Transaction against participant_ids and business rules.

    TODO(M04 - Khang):
    1. Kiểm tra proof_ref không rỗng và status != TxStatus.NEEDS_CLARIFICATION.
    2. Kiểm tra gross_amount > 0 và 0 <= discount_amount <= gross_amount.
    3. Nếu EXPENSE:
       - payer_id phải tồn tại trong participant_ids.
       - line_items không rỗng; tổng amount của line_items == gross_amount.
       - Mỗi LineItem phải có weights_map không rỗng, mọi weight >= 0 và tổng weight > 0,
         mọi key trong weights_map phải nằm trong participant_ids.
    4. Nếu REFUND:
       - refund_recipient_id phải tồn tại trong participant_ids.
       - parent_tx_id nên trỏ tới giao dịch EXPENSE gốc (kiểm tra ở validate_ledger).
    """
    raise NotImplementedError("TODO(M04 - Khang): Implement validate_transaction()")


def validate_ledger(ledger: TripLedger) -> list[ValidationIssue]:
    """Validate all transactions and cross-transaction references in a TripLedger.

    TODO(M04 - Khang):
    1. Kiểm tra danh sách active participants không rỗng và không trùng participant_id.
    2. Kiểm tra không trùng tx_id; gọi validate_transaction cho từng giao dịch.
    3. Với mỗi REFUND, kiểm tra parent_tx_id tồn tại là EXPENSE và tổng refund trên 1 tx
       không vượt quá gross_amount - discount_amount của giao dịch gốc.
    """
    raise NotImplementedError("TODO(M04 - Khang): Implement validate_ledger()")
