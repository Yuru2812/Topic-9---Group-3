"""Core settlement & debt simplification engine for Topic 9.

Phụ trách chính: M06 - Nguyễn Minh Huy (nhánh feature/m06-settlement-engine).
Nhiệm vụ: Thuật toán chia trọng số, LineItem, phân bổ giảm giá, Largest Remainder,
hạch toán Refund chéo người và Greedy Debt Simplification.
"""

from __future__ import annotations

from src.models import Allocation, DiscountRule, Transfer, TripLedger


def allocate_with_largest_remainder(
    total_amount: int, weights_map: dict[str, int]
) -> dict[str, int]:
    """Split an integer VND amount proportionally by integer weights with 0đ rounding drift.

    TODO(M06 - Huy):
    - Kiểm tra total_amount >= 0 và tổng trọng số > 0.
    - Tính phần nguyên floor(total_amount * w / sum_w) và phần dư (remainder).
    - Phân phối phần tiền lẻ còn thiếu (+1đ) theo thứ tự remainder giảm dần
      (tie-break theo participant_id tăng dần để kết quả tất định).
    - Bảo đảm sum(result.values()) == total_amount.
    """
    raise NotImplementedError("TODO(M06 - Huy): Implement allocate_with_largest_remainder()")


def allocate_discount(
    gross_shares: dict[str, int],
    discount_amount: int,
    discount_rule: DiscountRule,
) -> dict[str, int]:
    """Allocate a bill-level discount across participants with non-zero gross shares.

    TODO(M06 - Huy):
    - Nếu discount_amount == 0: trả về 0 cho mọi người.
    - Nếu DiscountRule.PROPORTIONAL: dùng allocate_with_largest_remainder(discount_amount, gross_shares).
    - Nếu DiscountRule.EQUAL: chia đều cho các participant có gross_share > 0
      bằng allocate_with_largest_remainder(discount_amount, {p: 1 for p, v in gross_shares.items() if v > 0}).
    """
    raise NotImplementedError("TODO(M06 - Huy): Implement allocate_discount()")


def compute_allocations(ledger: TripLedger) -> list[Allocation]:
    """Compute per-transaction, per-participant Allocations for all EXPENSE transactions.

    TODO(M06 - Huy):
    - Tính tổng REFUND gắn vào từng EXPENSE (qua parent_tx_id) để ra chi phí ròng của tx.
    - Phân bổ từng LineItem bằng allocate_with_largest_remainder (co giãn tỷ lệ nếu có refund trên tx).
    - Phân bổ discount bằng allocate_discount().
    - Trả về danh sách Allocation(tx_id, participant_id, gross_share, discount_share, net_share).
    """
    raise NotImplementedError("TODO(M06 - Huy): Implement compute_allocations()")


def compute_net_balances(ledger: TripLedger) -> dict[str, int]:
    """Compute NetBalance[p] = Paid[p] - RefundReceived[p] - FairShare[p] for all active participants.

    TODO(M06 - Huy):
    - Paid[payer_id] += (tx.gross_amount - tx.discount_amount) với mỗi EXPENSE.
    - RefundReceived[refund_recipient_id] += tx.gross_amount với mỗi REFUND.
    - FairShare[p] += allocation.net_share.
    - Kiểm tra bất biến: sum(net_balances.values()) == 0.
    """
    raise NotImplementedError("TODO(M06 - Huy): Implement compute_net_balances()")


def simplify_debts(net_balances: dict[str, int]) -> list[Transfer]:
    """Minimize number of transfers (<= N - 1) using Greedy Matching.

    TODO(M06 - Huy):
    - Kiểm tra sum(net_balances.values()) == 0.
    - Tách creditors (net > 0) và debtors (net < 0).
    - Ghép cặp người nợ nhiều nhất với người nhận nhiều nhất bằng heapq / sort
      đến khi tất cả về 0.
    """
    raise NotImplementedError("TODO(M06 - Huy): Implement simplify_debts()")
