"""Reporting & transparent member-breakdown helpers for Topic 9.

Phụ trách chính: M05 - Trương Cẩm Tú Nga (MSSV: 25127427, nhánh feature/m05-schema-reporting).
Nhiệm vụ: Tạo bảng giải trình chi tiết từng người, bảng tổng hợp số dư và xuất báo cáo Markdown/CSV.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any, Mapping, Sequence

from src.models import (
    Allocation,
    ApprovalDecision,
    Transfer,
    TripLedger,
    TxStatus,
    TxType,
    WorkflowState,
)


# =============================================================================
# Formatting Helpers
# =============================================================================


def format_vnd(amount: int, *, signed: bool = False, currency: str = "đ") -> str:
    """Format an integer VND amount with thousands separators."""
    if signed:
        if amount > 0:
            return f"+{amount:,}{currency}"
        if amount < 0:
            return f"-{abs(amount):,}{currency}"
        return f"0{currency}"
    if amount < 0:
        return f"-{abs(amount):,}{currency}"
    return f"{amount:,}{currency}"


def _balance_status_label(net_balance: int) -> str:
    if net_balance > 0:
        return "Được nhận lại"
    if net_balance < 0:
        return "Phải trả thêm"
    return "Đã cân bằng"


def _ensure_int_balance(value: Any, participant_id: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(
            f"net_balances['{participant_id}'] must be an integer VND amount, "
            f"got {type(value).__name__}."
        )
    return value


# =============================================================================
# Core Functions (Frozen Contract for UI, Engine & Tests)
# =============================================================================


def build_member_breakdown_rows(
    ledger: TripLedger, allocations: list[Allocation]
) -> list[dict]:
    """Build transparent per-transaction, per-member explanation rows for UI & Report.

    Returns rows ready for st.dataframe / Markdown tables with keys:
    [{"tx_id", "title", "participant", "gross_share", "discount_share", "net_share"}]
    """
    tx_map = {tx.tx_id: tx for tx in ledger.transactions}
    name_map = {p.participant_id: p.name for p in ledger.participants}

    rows: list[dict[str, Any]] = []
    for alloc in allocations:
        tx = tx_map.get(alloc.tx_id)
        rows.append(
            {
                "tx_id": alloc.tx_id,
                "title": tx.title if tx else "",
                "participant": name_map.get(alloc.participant_id, alloc.participant_id),
                "gross_share": alloc.gross_share,
                "discount_share": alloc.discount_share,
                "net_share": alloc.net_share,
            }
        )
    return rows


def build_summary_rows(
    ledger: TripLedger, net_balances: dict[str, int]
) -> list[dict]:
    """Build per-member summary rows: Paid, RefundReceived, FairShare, NetBalance, Status.

    Uses the core accounting identity:
        NetBalance[p] = TotalPaid[p] - TotalRefundReceived[p] - TotalFairShare[p]
    therefore:
        TotalFairShare[p] = TotalPaid[p] - TotalRefundReceived[p] - NetBalance[p]
    """
    ordered_ids = list(ledger.active_participant_ids())
    for pid in net_balances:
        if pid not in ordered_ids:
            ordered_ids.append(pid)

    name_map = {p.participant_id: p.name for p in ledger.participants}
    paid: dict[str, int] = {pid: 0 for pid in ordered_ids}
    refund_received: dict[str, int] = {pid: 0 for pid in ordered_ids}

    for tx in ledger.transactions:
        if tx.status != TxStatus.VALID:
            continue
        if tx.tx_type == TxType.EXPENSE and tx.payer_id in paid:
            paid[tx.payer_id] += tx.gross_amount - tx.discount_amount
        elif tx.tx_type == TxType.REFUND and tx.refund_recipient_id in refund_received:
            refund_received[tx.refund_recipient_id] += tx.gross_amount

    rows: list[dict[str, Any]] = []
    for pid in ordered_ids:
        net = _ensure_int_balance(net_balances.get(pid, 0), pid)
        total_paid = paid[pid]
        total_refund = refund_received[pid]
        total_fair_share = total_paid - total_refund - net
        rows.append(
            {
                "participant_id": pid,
                "participant": name_map.get(pid, pid),
                "total_paid": total_paid,
                "total_refund_received": total_refund,
                "total_fair_share": total_fair_share,
                "net_balance": net,
                "status": _balance_status_label(net),
            }
        )
    return rows


def export_settlement_markdown(
    ledger: TripLedger,
    net_balances: dict[str, int],
    transfers: list[Transfer],
    *,
    allocations: Sequence[Allocation] | None = None,
) -> str:
    """Export the settlement summary and optimal transfers as Markdown text.

    Includes trip name, approval version & workflow state, NetBalance summary table
    (with Sum(NetBalance) == 0 invariant verification), optimal transfer instructions,
    optional per-transaction breakdown, member approvals, and audit trail.
    """
    currency_unit = "đ" if ledger.currency.upper() == "VND" else f" {ledger.currency}"
    summary_rows = build_summary_rows(ledger, net_balances)
    state = ledger.approval_state
    name_map = {p.participant_id: p.name for p in ledger.participants}

    total_paid_all = sum(r["total_paid"] for r in summary_rows)
    total_refund_all = sum(r["total_refund_received"] for r in summary_rows)
    total_fair_all = sum(r["total_fair_share"] for r in summary_rows)
    total_net_all = sum(r["net_balance"] for r in summary_rows)
    invariant_ok = total_net_all == 0

    lines: list[str] = [
        f"# Báo Cáo Quyết Toán Chi Phí: {ledger.trip_name}",
        "",
        f"- **Phiên bản sổ cái:** `v{state.version}`",
        f"- **Trạng thái quy trình:** `{state.workflow_state.value}`",
        f"- **Đơn vị tiền tệ:** `{ledger.currency}`",
        f"- **Kiểm tra bất biến (`Sum(NetBalance) == 0`):** "
        f"{'Đạt (`0' + currency_unit + '`)' if invariant_ok else 'Lệch (`' + format_vnd(total_net_all, signed=True, currency=currency_unit) + '`)'}",
        "",
        "---",
        "",
        "## 1. Bảng Tổng Hợp Dòng Tiền & Số Dư Ròng",
        "",
        "| Thành viên | Đã chi (`TotalPaid`) | Đã nhận hoàn (`RefundReceived`) | Phần chịu (`FairShare`) | Số dư ròng (`NetBalance`) | Kết luận |",
        "| :--- | ---: | ---: | ---: | ---: | :--- |",
    ]

    for row in summary_rows:
        lines.append(
            f"| **{row['participant']}** | "
            f"{format_vnd(row['total_paid'], currency=currency_unit)} | "
            f"{format_vnd(row['total_refund_received'], currency=currency_unit)} | "
            f"{format_vnd(row['total_fair_share'], currency=currency_unit)} | "
            f"**{format_vnd(row['net_balance'], signed=True, currency=currency_unit)}** | "
            f"{row['status']} |"
        )

    lines.append(
        f"| **Tổng kiểm chứng** | "
        f"**{format_vnd(total_paid_all, currency=currency_unit)}** | "
        f"**{format_vnd(total_refund_all, currency=currency_unit)}** | "
        f"**{format_vnd(total_fair_all, currency=currency_unit)}** | "
        f"**{format_vnd(total_net_all, signed=True, currency=currency_unit)}** | "
        f"**{'Bảo toàn tiền ✓' if invariant_ok else 'Cần kiểm tra ✗'}** |"
    )

    section_num = 2
    if allocations:
        breakdown_rows = build_member_breakdown_rows(ledger, list(allocations))
        lines.extend(
            [
                "",
                f"## {section_num}. Bảng Giải Trình Phân Bổ Theo Giao Dịch",
                "",
                "| Mã GD | Giao dịch | Thành viên | Phần trước giảm | Phần giảm giá | Phần chịu ròng |",
                "| :--- | :--- | :--- | ---: | ---: | ---: |",
            ]
        )
        for brow in breakdown_rows:
            lines.append(
                f"| `{brow['tx_id']}` | {brow['title']} | **{brow['participant']}** | "
                f"{format_vnd(brow['gross_share'], currency=currency_unit)} | "
                f"{format_vnd(brow['discount_share'], currency=currency_unit)} | "
                f"**{format_vnd(brow['net_share'], currency=currency_unit)}** |"
            )
        section_num += 1

    lines.extend(["", f"## {section_num}. Danh Sách Lệnh Chuyển Khoản Tối Ưu", ""])

    if state.workflow_state not in (WorkflowState.LOCKED, WorkflowState.SETTLED):
        lines.append(
            "> **Lưu ý:** Sổ cái hiện chưa ở trạng thái `LOCKED` (cần 100% thành viên `APPROVED`). "
            "Danh sách lệnh chuyển khoản bên dưới chỉ mang tính xem trước."
        )
        lines.append("")

    if transfers:
        lines.extend(
            [
                "| STT | Người chuyển | Người nhận | Số tiền | Trạng thái |",
                "| :-: | :--- | :--- | ---: | :---: |",
            ]
        )
        for idx, tr in enumerate(transfers, start=1):
            from_name = name_map.get(tr.from_participant, tr.from_participant)
            to_name = name_map.get(tr.to_participant, tr.to_participant)
            paid_label = "Đã chuyển ✓" if tr.paid else "Chờ chuyển"
            lines.append(
                f"| {idx} | **{from_name}** | **{to_name}** | "
                f"**{format_vnd(tr.amount, currency=currency_unit)}** | {paid_label} |"
            )
    else:
        lines.append("*(Không có lệnh chuyển khoản cần thực hiện.)*")

    section_num += 1
    lines.extend(
        [
            "",
            f"## {section_num}. Trạng Thái Đồng Thuận & Nhật Ký Kiểm Toán",
            "",
            f"| Thành viên | Trạng thái duyệt (`v{state.version}`) |",
            "| :--- | :---: |",
        ]
    )

    for pid in ledger.active_participant_ids():
        decision = state.approvals.get(pid, ApprovalDecision.PENDING)
        lines.append(f"| **{name_map.get(pid, pid)}** | `{decision.value}` |")

    if state.audit_log:
        lines.extend(
            [
                "",
                "### Nhật ký kiểm toán (`Audit Log`)",
                "",
                "| Thời gian | Version | Tác nhân | Hành động | Lý do / Chi tiết |",
                "| :--- | :-: | :--- | :--- | :--- |",
            ]
        )
        for entry in state.audit_log:
            extra = " — ".join(part for part in (entry.reason, entry.details) if part) or "—"
            lines.append(
                f"| `{entry.timestamp}` | `v{entry.version}` | {entry.actor} | "
                f"`{entry.action}` | {extra} |"
            )

    lines.append("")
    return "\n".join(lines)


# =============================================================================
# Additional CSV & File Export Utilities (for Streamlit Download Buttons)
# =============================================================================


def _rows_to_csv(fieldnames: list[str], rows: Sequence[Mapping[str, Any]]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buffer.getvalue()


def export_breakdown_csv(
    ledger: TripLedger, allocations: list[Allocation]
) -> str:
    """Export per-transaction member breakdown rows to a UTF-8 CSV string."""
    fieldnames = [
        "tx_id",
        "title",
        "participant",
        "gross_share",
        "discount_share",
        "net_share",
    ]
    return _rows_to_csv(fieldnames, build_member_breakdown_rows(ledger, allocations))


def export_summary_csv(
    ledger: TripLedger, net_balances: dict[str, int]
) -> str:
    """Export aggregated member summary rows to a UTF-8 CSV string."""
    fieldnames = [
        "participant_id",
        "participant",
        "total_paid",
        "total_refund_received",
        "total_fair_share",
        "net_balance",
        "status",
    ]
    return _rows_to_csv(fieldnames, build_summary_rows(ledger, net_balances))


def export_transfers_csv(transfers: list[Transfer]) -> str:
    """Export optimal settlement transfer rows to a UTF-8 CSV string."""
    fieldnames = ["from_participant", "to_participant", "amount", "paid"]
    return _rows_to_csv(fieldnames, [tr.to_dict() for tr in transfers])


def save_text_report(
    content: str, path: str | Path, *, utf8_bom: bool = False
) -> Path:
    """Persist a Markdown or CSV report string to disk."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    encoding = "utf-8-sig" if utf8_bom else "utf-8"
    target.write_text(content, encoding=encoding)
    return target