"""Reporting & transparent member-breakdown helpers for Topic 9.

Phụ trách chính: M05 - Trương Cẩm Tú Nga (MSSV: 25127427, nhánh feature/m05-schema-reporting).
Nhiệm vụ: Tạo bảng giải trình chi tiết từng người, bảng tổng hợp số dư và xuất báo cáo Markdown/CSV.

Contract functions (aligned 1-to-1 with Group 3 repo):
- build_member_breakdown_rows(ledger, allocations) -> list[dict]
- build_summary_rows(ledger, net_balances) -> list[dict]
- export_settlement_markdown(ledger, net_balances, transfers) -> str
"""

from __future__ import annotations

import csv
import io
from typing import Any, Mapping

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
# Formatting, Markdown Escaping & Gate Helpers
# =============================================================================


def format_vnd(amount: int, *, signed: bool = False, currency: str = "đ") -> str:
    """Format integer VND amount cleanly (e.g., 1,200,000đ or +493,000đ)."""
    if signed:
        if amount > 0:
            return f"+{amount:,}{currency}"
        if amount < 0:
            return f"-{abs(amount):,}{currency}"
        return f"0{currency}"
    if amount < 0:
        return f"-{abs(amount):,}{currency}"
    return f"{amount:,}{currency}"


def escape_markdown_cell(value: Any) -> str:
    """Sanitize a value for safe rendering inside a Markdown table cell.

    - Escapes `|` as `\\|` so values like 'An | Nhóm A' do not create extra columns.
    - Converts CRLF/CR/LF newlines to `<br>` so multi-line notes or audit reasons
      do not break table rows.
    """
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("|", r"\|")
    text = text.replace("\n", "<br>")
    return text


def _md_code_cell(value: Any, *, fallback: str = "—") -> str:
    """Safely render a value as inline code inside a Markdown table cell."""
    if value is None or str(value) == "":
        return fallback
    sanitized = escape_markdown_cell(value)
    if "<br>" in sanitized or "`" in sanitized:
        # Avoid breaking inline code spans across <br> or embedded backticks
        return sanitized.replace("`", r"\`")
    return f"`{sanitized}`"


def is_settlement_locked(ledger: TripLedger) -> bool:
    """Return True iff the ledger has passed the Agreement Gate (LOCKED or SETTLED)."""
    return ledger.approval_state.workflow_state in (
        WorkflowState.LOCKED,
        WorkflowState.SETTLED,
    )


def get_displayable_transfers(
    ledger: TripLedger, transfers: list[Transfer] | None = None
) -> list[Transfer]:
    """Return transfers ONLY when ledger is LOCKED or SETTLED; otherwise empty list."""
    if not is_settlement_locked(ledger):
        return []
    return list(ledger.transfers if transfers is None else transfers)


def check_balance_invariant(net_balances: Mapping[str, int]) -> tuple[bool, int]:
    """Verify conservation-of-money invariant: Sum(NetBalance) == 0."""
    total_net = sum(int(v) for v in net_balances.values())
    return (total_net == 0, total_net)


def _participant_name_map(ledger: TripLedger) -> dict[str, str]:
    return {p.participant_id: p.name for p in ledger.participants}


def _balance_status_label(net_balance: int) -> str:
    if net_balance > 0:
        return "Được nhận lại"
    if net_balance < 0:
        return "Phải trả thêm"
    return "Đã cân bằng"


# =============================================================================
# Contract Function 1: Member Breakdown Rows
# =============================================================================


def build_member_breakdown_rows(
    ledger: TripLedger, allocations: list[Allocation]
) -> list[dict[str, Any]]:
    """Build transparent per-transaction, per-member explanation rows for UI & Report.

    Returns a list of dicts ready for st.dataframe / Markdown tables:
        [{"tx_id": ..., "title": ..., "participant": ...,
          "gross_share": ..., "discount_share": ..., "net_share": ...}]
    """
    tx_titles = {tx.tx_id: tx.title for tx in ledger.transactions}
    name_map = _participant_name_map(ledger)

    rows: list[dict[str, Any]] = []
    for alloc in allocations:
        rows.append(
            {
                "tx_id": alloc.tx_id,
                "title": tx_titles.get(alloc.tx_id, ""),
                "participant": name_map.get(alloc.participant_id, alloc.participant_id),
                "gross_share": alloc.gross_share,
                "discount_share": alloc.discount_share,
                "net_share": alloc.net_share,
            }
        )
    return rows


# =============================================================================
# Contract Function 2: Per-Member Summary Rows
# =============================================================================


def build_summary_rows(
    ledger: TripLedger,
    net_balances: dict[str, int],
    *,
    allocations: list[Allocation] | None = None,
) -> list[dict[str, Any]]:
    """Build per-member summary rows: Paid, RefundReceived, FairShare, NetBalance, Status.

    Uses the core accounting identity:
        NetBalance[p] = TotalPaid[p] - TotalRefundReceived[p] - TotalFairShare[p]
    Therefore, when only `net_balances` is supplied:
        TotalFairShare[p] = TotalPaid[p] - TotalRefundReceived[p] - NetBalance[p].
    If `allocations` is also provided, cross-checks FairShare against the sum of
    per-transaction `net_share` for each member.
    """
    name_map = _participant_name_map(ledger)
    ordered_ids: list[str] = list(ledger.active_participant_ids())
    for pid in net_balances:
        if pid not in ordered_ids:
            ordered_ids.append(pid)

    paid: dict[str, int] = {pid: 0 for pid in ordered_ids}
    refund_rec: dict[str, int] = {pid: 0 for pid in ordered_ids}

    for tx in ledger.transactions:
        if tx.status != TxStatus.VALID:
            continue
        if tx.tx_type == TxType.EXPENSE and tx.payer_id in paid:
            paid[tx.payer_id] += tx.effective_paid
        elif tx.tx_type == TxType.REFUND and tx.refund_recipient_id in refund_rec:
            refund_rec[tx.refund_recipient_id] += tx.gross_amount

    alloc_share: dict[str, int] | None = None
    if allocations is not None:
        alloc_share = {pid: 0 for pid in ordered_ids}
        for alloc in allocations:
            if alloc.participant_id in alloc_share:
                alloc_share[alloc.participant_id] += alloc.net_share

    rows: list[dict[str, Any]] = []
    for pid in ordered_ids:
        net = int(net_balances.get(pid, 0))
        fair_share = paid[pid] - refund_rec[pid] - net
        if alloc_share is not None and alloc_share[pid] != fair_share:
            raise ValueError(
                f"FairShare mismatch for '{pid}': derived from net_balance={fair_share}, "
                f"sum of allocations={alloc_share[pid]}."
            )
        rows.append(
            {
                "participant": name_map.get(pid, pid),
                "total_paid": paid[pid],
                "total_refund_received": refund_rec[pid],
                "total_fair_share": fair_share,
                "net_balance": net,
                "status": _balance_status_label(net),
            }
        )
    return rows


# =============================================================================
# Contract Function 3: Export Settlement Markdown
# =============================================================================


def export_settlement_markdown(
    ledger: TripLedger,
    net_balances: dict[str, int],
    transfers: list[Transfer],
    *,
    allocations: list[Allocation] | None = None,
    include_audit_log: bool = True,
) -> str:
    """Export the review/settlement report as safe Markdown text.

    Agreement Gate enforcement:
    - When workflow_state is LOCKED or SETTLED: exports full NetBalance summary
      AND optimal transfer instructions.
    - Before LOCKED (DRAFT / PENDING_REVIEW / DISPUTED): displays the member
      fair-share breakdown for group review and DOES NOT display or export any
      transfer instructions.
    """
    currency_symbol = "đ" if ledger.currency.upper() == "VND" else f" {ledger.currency}"
    name_map = _participant_name_map(ledger)
    state = ledger.approval_state
    locked = is_settlement_locked(ledger)
    summary_rows = build_summary_rows(ledger, net_balances, allocations=allocations)
    invariant_ok, total_net = check_balance_invariant(net_balances)

    active_names = ", ".join(
        escape_markdown_cell(name_map.get(p, p)) for p in ledger.active_participant_ids()
    )

    lines: list[str] = [
        f"# Báo Cáo Quyết Toán Chi Phí: {escape_markdown_cell(ledger.trip_name)}",
        "",
        f"- **Đơn vị tiền tệ:** `{escape_markdown_cell(ledger.currency)}`",
        f"- **Phiên bản sổ cái:** `v{state.version}`",
        f"- **Trạng thái quy trình:** `{state.workflow_state.value}`",
        f"- **Thành viên:** {active_names or '(trống)'}",
        "",
    ]

    if not locked:
        lines.extend(
            [
                f"> **Đang chờ đồng thuận (`{state.workflow_state.value}` — `v{state.version}`):** "
                "Lệnh chuyển khoản tối ưu chưa được mở khóa. Vui lòng rà soát bảng phần chia bên dưới "
                "và xác nhận `APPROVED` (100% thành viên) để chuyển sổ sang trạng thái `LOCKED`.",
                "",
            ]
        )

    # Section 1: Transaction Ledger
    lines.extend(
        [
            "## 1. Sổ Chứng Từ Giao Dịch",
            "",
            "| Mã GD | Loại | Nội dung | Người chi / Nhận hoàn | Số tiền gốc | Giảm giá | Chứng từ | Trạng thái |",
            "| :--- | :---: | :--- | :--- | ---: | ---: | :--- | :---: |",
        ]
    )
    if ledger.transactions:
        for tx in ledger.transactions:
            if tx.tx_type == TxType.EXPENSE:
                payer_label = name_map.get(tx.payer_id or "", tx.payer_id or "—")
                actor = f"Chi: {escape_markdown_cell(payer_label)}"
            else:
                rec_label = name_map.get(
                    tx.refund_recipient_id or "", tx.refund_recipient_id or "—"
                )
                parent_ref = escape_markdown_cell(tx.parent_tx_id or "—")
                actor = f"Hoàn cho: {escape_markdown_cell(rec_label)} (gốc: {parent_ref})"
            proof_cell = _md_code_cell(tx.proof_ref, fallback="*(thiếu)*")
            lines.append(
                f"| {_md_code_cell(tx.tx_id)} | `{tx.tx_type.value}` | "
                f"{escape_markdown_cell(tx.title)} | {actor} | "
                f"{format_vnd(tx.gross_amount, currency=currency_symbol)} | "
                f"{format_vnd(tx.discount_amount, currency=currency_symbol)} | "
                f"{proof_cell} | `{tx.status.value}` |"
            )
    else:
        lines.append("| — | — | *(Chưa có giao dịch)* | — | 0đ | 0đ | — | — |")

    # Optional Section: Itemized Breakdown if allocations were supplied
    section_num = 2
    if allocations is not None:
        breakdown_rows = build_member_breakdown_rows(ledger, allocations)
        lines.extend(
            [
                "",
                f"## {section_num}. Bảng Giải Trình Phân Bổ Từng Giao Dịch",
                "",
                "| Mã GD | Nội dung | Thành viên | Phần trước giảm | Phần giảm giá | Phần chịu ròng |",
                "| :--- | :--- | :--- | ---: | ---: | ---: |",
            ]
        )
        for row in breakdown_rows:
            lines.append(
                f"| {_md_code_cell(row['tx_id'])} | {escape_markdown_cell(row['title'])} | "
                f"**{escape_markdown_cell(row['participant'])}** | "
                f"{format_vnd(row['gross_share'], currency=currency_symbol)} | "
                f"{format_vnd(row['discount_share'], currency=currency_symbol)} | "
                f"**{format_vnd(row['net_share'], currency=currency_symbol)}** |"
            )
        section_num += 1

    # Summary / Share Review Table
    total_paid_all = sum(r["total_paid"] for r in summary_rows)
    total_refund_all = sum(r["total_refund_received"] for r in summary_rows)
    total_share_all = sum(r["total_fair_share"] for r in summary_rows)
    invariant_badge = "✓ Bảo toàn tiền tệ" if invariant_ok else "✗ Lệch bất biến"

    if locked:
        lines.extend(
            [
                "",
                f"## {section_num}. Bảng Tổng Hợp Dòng Tiền & Số Dư Ròng",
                "",
                "| Thành viên | Đã chi (`TotalPaid`) | Nhận hoàn (`RefundReceived`) | Phần chịu (`FairShare`) | Số dư ròng (`NetBalance`) | Kết luận |",
                "| :--- | ---: | ---: | ---: | ---: | :--- |",
            ]
        )
        for r in summary_rows:
            lines.append(
                f"| **{escape_markdown_cell(r['participant'])}** | "
                f"{format_vnd(r['total_paid'], currency=currency_symbol)} | "
                f"{format_vnd(r['total_refund_received'], currency=currency_symbol)} | "
                f"{format_vnd(r['total_fair_share'], currency=currency_symbol)} | "
                f"**{format_vnd(r['net_balance'], signed=True, currency=currency_symbol)}** | "
                f"{escape_markdown_cell(r['status'])} |"
            )
        lines.append(
            f"| **Tổng kiểm chứng** | "
            f"**{format_vnd(total_paid_all, currency=currency_symbol)}** | "
            f"**{format_vnd(total_refund_all, currency=currency_symbol)}** | "
            f"**{format_vnd(total_share_all, currency=currency_symbol)}** | "
            f"**{format_vnd(total_net, signed=True, currency=currency_symbol)}** | "
            f"**{invariant_badge}** |"
        )
    else:
        lines.extend(
            [
                "",
                f"## {section_num}. Bảng Phần Chia Chờ Thành Viên Rà Soát & Duyệt",
                "",
                "| Thành viên | Đã chi (`TotalPaid`) | Nhận hoàn (`RefundReceived`) | Phần chịu (`FairShare`) |",
                "| :--- | ---: | ---: | ---: |",
            ]
        )
        for r in summary_rows:
            lines.append(
                f"| **{escape_markdown_cell(r['participant'])}** | "
                f"{format_vnd(r['total_paid'], currency=currency_symbol)} | "
                f"{format_vnd(r['total_refund_received'], currency=currency_symbol)} | "
                f"**{format_vnd(r['total_fair_share'], currency=currency_symbol)}** |"
            )
        lines.append(
            f"| **Tổng cộng** | "
            f"**{format_vnd(total_paid_all, currency=currency_symbol)}** | "
            f"**{format_vnd(total_refund_all, currency=currency_symbol)}** | "
            f"**{format_vnd(total_share_all, currency=currency_symbol)}** |"
        )
    section_num += 1

    # Optimal Transfers Table (strictly gated behind LOCKED / SETTLED)
    lines.extend(
        [
            "",
            f"## {section_num}. Danh Sách Lệnh Chuyển Khoản Tối Ưu",
            "",
        ]
    )
    if not locked:
        lines.append(
            f"*(Chưa hiển thị lệnh chuyển khoản vì sổ cái đang ở trạng thái `{state.workflow_state.value}`. "
            "Lệnh chuyển khoản chỉ được hiển thị và xuất khi sổ chuyển sang `LOCKED` hoặc `SETTLED`.)*"
        )
    else:
        display_transfers = get_displayable_transfers(ledger, transfers)
        if display_transfers:
            lines.extend(
                [
                    "| STT | Người chuyển | Người nhận | Số tiền | Trạng thái |",
                    "| :-: | :--- | :--- | ---: | :---: |",
                ]
            )
            for idx, tr in enumerate(display_transfers, start=1):
                from_name = escape_markdown_cell(
                    name_map.get(tr.from_participant, tr.from_participant)
                )
                to_name = escape_markdown_cell(
                    name_map.get(tr.to_participant, tr.to_participant)
                )
                paid_label = "Đã chuyển" if tr.paid else "Chờ chuyển"
                lines.append(
                    f"| {idx} | **{from_name}** | **{to_name}** | "
                    f"**{format_vnd(tr.amount, currency=currency_symbol)}** | {paid_label} |"
                )
        else:
            lines.append("*(Không có lệnh chuyển khoản nào cần thực hiện.)*")
    section_num += 1

    # Agreement Gate Status
    lines.extend(
        [
            "",
            f"## {section_num}. Trạng Thái Đồng Thuận (`v{state.version}`)",
            "",
            "| Thành viên | Quyết định |",
            "| :--- | :---: |",
        ]
    )
    for pid in ledger.active_participant_ids():
        decision = state.approvals.get(pid, ApprovalDecision.PENDING)
        lines.append(
            f"| **{escape_markdown_cell(name_map.get(pid, pid))}** | `{decision.value}` |"
        )
    section_num += 1

    # Audit Log
    if include_audit_log:
        lines.extend(["", f"## {section_num}. Nhật Ký Kiểm Toán (Audit Log)", ""])
        if state.audit_log:
            lines.extend(
                [
                    "| Thời gian (UTC) | Phiên bản | Tác nhân | Hành động | Lý do | Chi tiết |",
                    "| :--- | :-: | :--- | :--- | :--- | :--- |",
                ]
            )
            for entry in state.audit_log:
                reason_cell = escape_markdown_cell(entry.reason) if entry.reason else "—"
                details_cell = escape_markdown_cell(entry.details) if entry.details else "—"
                lines.append(
                    f"| {_md_code_cell(entry.timestamp)} | `v{entry.version}` | "
                    f"{escape_markdown_cell(entry.actor)} | {_md_code_cell(entry.action)} | "
                    f"{reason_cell} | {details_cell} |"
                )
        else:
            lines.append("*(Chưa có bản ghi kiểm toán.)*")

    lines.append("")
    return "\n".join(lines)


# =============================================================================
# Bonus CSV Exporters (for Streamlit download buttons)
# =============================================================================


def _rows_to_csv(fieldnames: list[str], rows: list[dict[str, Any]]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buffer.getvalue()


def export_breakdown_csv(ledger: TripLedger, allocations: list[Allocation]) -> str:
    """Export per-transaction breakdown rows to CSV string."""
    rows = build_member_breakdown_rows(ledger, allocations)
    return _rows_to_csv(
        ["tx_id", "title", "participant", "gross_share", "discount_share", "net_share"],
        rows,
    )


def export_summary_csv(ledger: TripLedger, net_balances: dict[str, int]) -> str:
    """Export per-member summary rows to CSV string."""
    rows = build_summary_rows(ledger, net_balances)
    return _rows_to_csv(
        [
            "participant",
            "total_paid",
            "total_refund_received",
            "total_fair_share",
            "net_balance",
            "status",
        ],
        rows,
    )


def export_transfers_csv(ledger: TripLedger, transfers: list[Transfer]) -> str:
    """Export optimal transfers to CSV string ONLY when ledger is LOCKED or SETTLED."""
    if not is_settlement_locked(ledger):
        raise ValueError(
            f"Cannot export transfers while workflow_state is "
            f"'{ledger.approval_state.workflow_state.value}'. "
            f"Ledger must be LOCKED or SETTLED first."
        )
    name_map = _participant_name_map(ledger)
    rows = [
        {
            "index": idx,
            "from_participant": name_map.get(tr.from_participant, tr.from_participant),
            "to_participant": name_map.get(tr.to_participant, tr.to_participant),
            "amount": tr.amount,
            "paid": tr.paid,
        }
        for idx, tr in enumerate(transfers, start=1)
    ]
    return _rows_to_csv(
        ["index", "from_participant", "to_participant", "amount", "paid"],
        rows,
    )