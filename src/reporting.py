"""Reporting & transparent member-breakdown helpers for Topic 9.

Phụ trách chính: M05 - Trương Cẩm Tú Nga (nhánh feature/m05-schema-reporting).
Nhiệm vụ: Tạo bảng giải trình chi tiết từng người, bảng tổng hợp số dư và xuất báo cáo Markdown.
"""

from __future__ import annotations

from src.models import Allocation, Transfer, TripLedger


def build_member_breakdown_rows(
    ledger: TripLedger, allocations: list[Allocation]
) -> list[dict]:
    """Build transparent per-transaction, per-member explanation rows for UI & Report.

    TODO(M05 - Nga):
    - Chuyển list[Allocation] thành danh sách dict dễ hiển thị lên st.dataframe / bảng Markdown:
      [{"tx_id": ..., "title": ..., "participant": ..., "gross_share": ..., "discount_share": ..., "net_share": ...}]
    """
    raise NotImplementedError("TODO(M05 - Nga): Implement build_member_breakdown_rows()")


def build_summary_rows(
    ledger: TripLedger, net_balances: dict[str, int]
) -> list[dict]:
    """Build per-member summary rows: Paid, RefundReceived, FairShare, NetBalance, Status.

    TODO(M05 - Nga):
    - Tổng hợp TotalPaid, TotalRefundReceived, TotalFairShare, NetBalance cho từng thành viên.
    """
    raise NotImplementedError("TODO(M05 - Nga): Implement build_summary_rows()")


def export_settlement_markdown(
    ledger: TripLedger,
    net_balances: dict[str, int],
    transfers: list[Transfer],
) -> str:
    """Export the locked settlement summary and optimal transfers as Markdown text.

    TODO(M05 - Nga):
    - Trả về chuỗi Markdown gồm tên chuyến đi, version đã khóa, bảng NetBalance và danh sách lệnh chuyển khoản.
    """
    raise NotImplementedError("TODO(M05 - Nga): Implement export_settlement_markdown()")
