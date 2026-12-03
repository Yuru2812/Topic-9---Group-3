"""Streamlit Web App for Topic 9: Settling Shared Trip Expenses.

Phụ trách chính: M02 - Nguyễn Nhật Thùy Khanh (nhánh feature/m02-streamlit-ui).
Tách biệt giao diện UI khỏi logic nghiệp vụ trong src/.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable
import streamlit as st

from src.models import (
    Allocation,
    ApprovalDecision,
    DiscountRule,
    LineItem,
    SplitType,
    Transaction,
    Transfer,
    TripLedger,
    TxStatus,
    TxType,
    WorkflowState,
    load_ledger_from_json,
)
from src.reporting import (
    build_member_breakdown_rows,
    build_summary_rows,
    export_settlement_markdown,
)
from src.settlement_engine import (
    compute_allocations,
    compute_net_balances,
    simplify_debts,
)
from src.validator import validate_ledger
from src.workflow_controller import WorkflowController, WorkflowError

SAMPLE_PATH = Path(__file__).resolve().parent / "data" / "sample_trip.json"

STATE_LABELS = {
    WorkflowState.DRAFT: "DRAFT (Soạn thảo)",
    WorkflowState.PENDING_REVIEW: "PENDING_REVIEW (Chờ duyệt)",
    WorkflowState.DISPUTED: "DISPUTED (Có khiếu nại)",
    WorkflowState.LOCKED: "LOCKED (Đã khóa sổ)",
    WorkflowState.SETTLED: "SETTLED (Hoàn tất)",
}

DECISION_BADGES = {
    ApprovalDecision.PENDING: "⏳ Chờ duyệt (PENDING)",
    ApprovalDecision.APPROVED: "✅ Đồng ý (APPROVED)",
    ApprovalDecision.DISPUTED: "⚠️ Khiếu nại (DISPUTED)",
}


def _format_vnd(amount: int) -> str:
    return f"{amount:,} VND"


def _participant_name_map(ledger: TripLedger) -> dict[str, str]:
    return {p.participant_id: p.name for p in ledger.participants}


def _next_tx_id(ledger: TripLedger) -> str:
    existing = {tx.tx_id for tx in ledger.transactions}
    idx = len(ledger.transactions) + 1
    while f"TX{idx:02d}" in existing:
        idx += 1
    return f"TX{idx:02d}"


def _next_item_id(
    ledger: TripLedger, staged_items: list[LineItem] | None = None
) -> str:
    existing = {
        item.item_id.strip()
        for tx in ledger.transactions
        for item in tx.line_items
    }
    if staged_items is None:
        staged_items = st.session_state.get("staged_line_items", [])
    existing.update(item.item_id.strip() for item in staged_items)
    idx = len(existing) + 1
    while f"LI{idx:02d}" in existing:
        idx += 1
    return f"LI{idx:02d}"


def _tx_id_exists(ledger: TripLedger, raw_tx_id: str) -> bool:
    clean = raw_tx_id.strip()
    return bool(clean) and any(
        tx.tx_id.strip() == clean for tx in ledger.transactions
    )


def _load_sample_ledger() -> TripLedger:
    return load_ledger_from_json(SAMPLE_PATH)


def _load_unclarified_demo_ledger() -> TripLedger:
    ledger = _load_sample_ledger()
    ledger.transactions.append(
        Transaction(
            tx_id=_next_tx_id(ledger),
            tx_type=TxType.EXPENSE,
            title="Cà phê sáng (ảnh hóa đơn mờ, chưa rõ người hưởng)",
            gross_amount=150_000,
            proof_ref="",
            status=TxStatus.NEEDS_CLARIFICATION,
            payer_id=ledger.active_participant_ids()[0],
            discount_amount=0,
            discount_rule=DiscountRule.PROPORTIONAL,
            line_items=[
                LineItem(
                    item_id=_next_item_id(ledger, staged_items=[]),
                    item_name="Đồ uống nhóm",
                    amount=150_000,
                    split_type=SplitType.SHARED,
                    weights_map={pid: 1 for pid in ledger.active_participant_ids()},
                )
            ],
            notes="Ví dụ chứng từ từ group chat bị thiếu ảnh chuyển khoản / hóa đơn.",
        )
    )
    return ledger


def init_session_state() -> None:
    if "ledger" not in st.session_state:
        st.session_state["ledger"] = _load_sample_ledger()
    if "staged_line_items" not in st.session_state:
        st.session_state["staged_line_items"] = []
    if "flash_message" not in st.session_state:
        st.session_state["flash_message"] = None


def _set_flash(kind: str, text: str) -> None:
    st.session_state["flash_message"] = (kind, text)


def _apply_ledger_edit(
    ledger: TripLedger,
    actor: str,
    reason: str,
    edit_fn: Callable[[TripLedger], None],
) -> tuple[bool, str]:
    """Apply a ledger mutation respecting the Agreement Gate state machine."""
    state = ledger.approval_state.workflow_state
    if state in (WorkflowState.LOCKED, WorkflowState.SETTLED):
        return False, "Sổ đã khóa hoặc đã quyết toán — không thể chỉnh sửa."
    if state == WorkflowState.DRAFT:
        edit_fn(ledger)
        return True, "Đã cập nhật sổ giao dịch (trạng thái DRAFT)."

    controller = WorkflowController(ledger)
    try:
        controller.reopen_and_edit(actor=actor, reason=reason, edit_fn=edit_fn)
        return (
            True,
            f"Đã mở khóa về DRAFT (v{ledger.approval_state.version}), ghi Audit Log và đặt lại toàn bộ phiếu duyệt.",
        )
    except NotImplementedError as exc:
        return False, f"Chưa thể mở khóa sửa vì WorkflowController chưa hoàn thiện: {exc}"
    except WorkflowError as exc:
        return False, str(exc)


def _safe_validate(ledger: TripLedger) -> tuple[list[Any] | None, str | None]:
    try:
        return validate_ledger(ledger), None
    except NotImplementedError as exc:
        return None, str(exc)


def _safe_compute_allocations(
    ledger: TripLedger,
) -> tuple[list[Allocation] | None, str | None]:
    try:
        return compute_allocations(ledger), None
    except (NotImplementedError, ValueError) as exc:
        return None, str(exc)


def _safe_compute_balances(
    ledger: TripLedger,
) -> tuple[dict[str, int] | None, str | None]:
    try:
        return compute_net_balances(ledger), None
    except (NotImplementedError, ValueError) as exc:
        return None, str(exc)


def _fallback_breakdown_rows(
    ledger: TripLedger, allocations: list[Allocation]
) -> list[dict[str, Any]]:
    tx_titles = {tx.tx_id: tx.title for tx in ledger.transactions}
    names = _participant_name_map(ledger)
    return [
        {
            "tx_id": alloc.tx_id,
            "title": tx_titles.get(alloc.tx_id, alloc.tx_id),
            "participant": f"{names.get(alloc.participant_id, alloc.participant_id)} ({alloc.participant_id})",
            "gross_share": alloc.gross_share,
            "discount_share": alloc.discount_share,
            "net_share": alloc.net_share,
        }
        for alloc in allocations
    ]


def _fallback_summary_rows(
    ledger: TripLedger,
    net_balances: dict[str, int],
    allocations: list[Allocation] | None,
) -> list[dict[str, Any]]:
    active_ids = ledger.active_participant_ids()
    names = _participant_name_map(ledger)
    paid = {pid: 0 for pid in active_ids}
    refund_rec = {pid: 0 for pid in active_ids}
    fair_share = {pid: 0 for pid in active_ids}

    for tx in ledger.transactions:
        if tx.status != TxStatus.VALID:
            continue
        if tx.tx_type == TxType.EXPENSE and tx.payer_id in paid:
            paid[tx.payer_id] += tx.gross_amount - tx.discount_amount
        elif tx.tx_type == TxType.REFUND and tx.refund_recipient_id in refund_rec:
            refund_rec[tx.refund_recipient_id] += tx.gross_amount

    if allocations is not None:
        for alloc in allocations:
            if alloc.participant_id in fair_share:
                fair_share[alloc.participant_id] += alloc.net_share
    else:
        for pid in active_ids:
            fair_share[pid] = paid[pid] - refund_rec[pid] - net_balances.get(pid, 0)

    rows: list[dict[str, Any]] = []
    for pid in active_ids:
        net = net_balances.get(pid, 0)
        if net > 0:
            status = "Được nhận lại"
        elif net < 0:
            status = "Phải trả thêm"
        else:
            status = "Cân bằng (0đ)"
        rows.append(
            {
                "participant_id": pid,
                "name": names.get(pid, pid),
                "TotalPaid": paid[pid],
                "TotalRefundReceived": refund_rec[pid],
                "TotalFairShare": fair_share[pid],
                "NetBalance": net,
                "Status": status,
            }
        )
    return rows


def _fallback_settlement_markdown(
    ledger: TripLedger,
    net_balances: dict[str, int],
    transfers: list[Transfer],
) -> str:
    names = _participant_name_map(ledger)
    lines = [
        f"# Báo cáo quyết toán — {ledger.trip_name}",
        "",
        f"- **Phiên bản:** `v{ledger.approval_state.version}`",
        f"- **Trạng thái:** `{ledger.approval_state.workflow_state.value}`",
        f"- **Kiểm tra bất biến Σ NetBalance:** `{sum(net_balances.values()):,} {ledger.currency}`",
        "",
        "## Số dư ròng cá nhân",
        "",
        "| Thành viên | NetBalance | Kết luận |",
        "| :--- | ---: | :--- |",
    ]
    for pid, net in net_balances.items():
        conclusion = (
            "Được nhận lại" if net > 0 else ("Phải trả thêm" if net < 0 else "Cân bằng")
        )
        lines.append(
            f"| {names.get(pid, pid)} (`{pid}`) | {net:+,} {ledger.currency} | {conclusion} |"
        )

    lines.extend(["", "## Danh sách lệnh chuyển khoản tối ưu", ""])
    if not transfers:
        lines.append("_Không có lệnh chuyển khoản nào cần thực hiện._")
    else:
        for idx, tr in enumerate(transfers, start=1):
            mark = "Đã chuyển" if tr.paid else "Chờ chuyển"
            lines.append(
                f"{idx}. **{names.get(tr.from_participant, tr.from_participant)} → "
                f"{names.get(tr.to_participant, tr.to_participant)}**: "
                f"`{tr.amount:,} {ledger.currency}` ({mark})"
            )
    return "\n".join(lines)


def _render_sidebar(ledger: TripLedger) -> str:
    names = _participant_name_map(ledger)
    active_ids = ledger.active_participant_ids()
    with st.sidebar:
        st.header("Điều khiển dữ liệu")
        if st.button(
            "Tải lại dữ liệu mẫu Chủ đề 9",
            key="btn_reload_sample",
            use_container_width=True,
        ):
            st.session_state["ledger"] = _load_sample_ledger()
            st.session_state["staged_line_items"] = []
            _set_flash("success", "Đã tải lại dữ liệu mẫu chuẩn Chủ đề 9 (An–Bình–Chi).")
            st.rerun()

        if st.button(
            "Demo thiếu chứng từ (NEEDS_CLARIFICATION)",
            key="btn_demo_unclarified",
            use_container_width=True,
        ):
            st.session_state["ledger"] = _load_unclarified_demo_ledger()
            st.session_state["staged_line_items"] = []
            _set_flash(
                "warning",
                "Đã thêm giao dịch thiếu proof_ref để minh họa cổng chặn NEEDS_CLARIFICATION.",
            )
            st.rerun()

        st.markdown("---")
        actor_options = ["Record-keeper", *active_ids]
        actor = st.selectbox(
            "Người thao tác hiện tại",
            options=actor_options,
            key="sidebar_actor",
            help="Được ghi vào Audit Log khi gửi duyệt, mở khóa sửa hoặc xác nhận chuyển khoản.",
        )

        st.markdown("---")
        st.subheader("Thành viên tham gia")
        for pid in active_ids:
            st.write(f"• **{names.get(pid, pid)}** (`{pid}`)")
        st.caption(f"Đơn vị tiền tệ: **{ledger.currency}**")
    return actor


def _render_header(ledger: TripLedger, issues: list[Any] | None) -> None:
    st.title("🧾 Quyết toán chi phí chuyến đi chung — Nhóm 3 (Chủ đề 9)")
    st.caption(f"Chuyến đi: **{ledger.trip_name}** | Đơn vị: `{ledger.currency}`")

    flash = st.session_state.pop("flash_message", None)
    if flash:
        kind, text = flash
        getattr(st, kind, st.info)(text)

    total_tx = len(ledger.transactions)
    valid_tx = sum(
        1
        for tx in ledger.transactions
        if tx.status == TxStatus.VALID and tx.proof_ref.strip()
    )
    active_ids = ledger.active_participant_ids()
    approved_count = sum(
        1
        for pid in active_ids
        if ledger.approval_state.approvals.get(pid) == ApprovalDecision.APPROVED
    )
    issue_text = f"{len(issues)} cảnh báo" if issues is not None else "Chờ validator"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Trạng thái quy trình", ledger.approval_state.workflow_state.value)
    col2.metric("Phiên bản sổ", f"v{ledger.approval_state.version}")
    col3.metric("Chứng từ hợp lệ", f"{valid_tx}/{total_tx}", delta=issue_text, delta_color="off")
    col4.metric("Phiếu đồng thuận", f"{approved_count}/{len(active_ids)}")


def _build_line_item_inputs(
    ledger: TripLedger, key_prefix: str = "li"
) -> tuple[str, SplitType, int, dict[str, int]]:
    active_ids = ledger.active_participant_ids()
    names = _participant_name_map(ledger)
    c1, c2, c3 = st.columns([2, 1.3, 1.3])
    item_name = c1.text_input("Tên món / hạng mục", value="Món mới", key=f"{key_prefix}_name")
    split_type_val = c2.selectbox(
        "Kiểu chia",
        options=[SplitType.SHARED.value, SplitType.INDIVIDUAL.value, SplitType.WEIGHTED.value],
        key=f"{key_prefix}_split",
    )
    split_type = SplitType(split_type_val)
    amount = int(
        c3.number_input(
            f"Số tiền ({ledger.currency})",
            min_value=1,
            step=10_000,
            value=100_000,
            key=f"{key_prefix}_amount",
        )
    )

    weights_map: dict[str, int] = {}
    if split_type == SplitType.INDIVIDUAL:
        target = st.selectbox(
            "Người sử dụng món riêng",
            options=active_ids,
            format_func=lambda pid: f"{names.get(pid, pid)} ({pid})",
            key=f"{key_prefix}_ind_member",
        )
        weights_map = {target: 1}
    elif split_type == SplitType.SHARED:
        selected = st.multiselect(
            "Nhóm người dùng chung (chia đều 1:1)",
            options=active_ids,
            default=active_ids[:2] if len(active_ids) >= 2 else active_ids,
            format_func=lambda pid: f"{names.get(pid, pid)} ({pid})",
            key=f"{key_prefix}_shared_members",
        )
        weights_map = {pid: 1 for pid in selected}
    else:
        st.caption("Trọng số nguyên cho từng thành viên (ví dụ: số đêm ở; nhập 0 nếu không tham gia):")
        cols = st.columns(max(1, len(active_ids)))
        for idx, pid in enumerate(active_ids):
            w = int(
                cols[idx].number_input(
                    f"{names.get(pid, pid)} ({pid})",
                    min_value=0,
                    step=1,
                    value=1,
                    key=f"{key_prefix}_w_{pid}",
                )
            )
            if w > 0:
                weights_map[pid] = w
    return item_name.strip(), split_type, amount, weights_map


def _render_tab1_ledger(
    ledger: TripLedger,
    actor: str,
    issues: list[Any] | None,
    validate_err: str | None,
) -> None:
    st.subheader("1.1. Danh sách chứng từ đã chuẩn hóa")
    rows = [
        {
            "tx_id": tx.tx_id,
            "tx_type": tx.tx_type.value,
            "title": tx.title,
            "payer_id": tx.payer_id or "—",
            "refund_recipient_id": tx.refund_recipient_id or "—",
            "parent_tx_id": tx.parent_tx_id or "—",
            "gross_amount": tx.gross_amount,
            "discount_amount": tx.discount_amount,
            "discount_rule": tx.discount_rule.value,
            "proof_ref": tx.proof_ref or "(Thiếu)",
            "status": tx.status.value,
        }
        for tx in ledger.transactions
    ]
    st.dataframe(rows, use_container_width=True)

    st.subheader("1.2. Kết quả kiểm tra đầu vào (Validator)")
    if validate_err:
        st.info(f"Đang chờ module kiểm tra đầu vào (`src/validator.py`): `{validate_err}`")
    elif issues:
        st.error(
            f"Phát hiện {len(issues)} vấn đề cần làm rõ (`NEEDS_CLARIFICATION` / `ERROR`). Không thể gửi duyệt khi còn lỗi."
        )
        st.dataframe([i.__dict__ for i in issues], use_container_width=True)
    else:
        st.success("Tất cả chứng từ đều hợp lệ (0 lỗi). Sẵn sàng tính phân bổ và gửi duyệt.")

    locked_or_settled = ledger.approval_state.workflow_state in (
        WorkflowState.LOCKED,
        WorkflowState.SETTLED,
    )

    unclarified = [
        tx
        for tx in ledger.transactions
        if tx.status == TxStatus.NEEDS_CLARIFICATION or not tx.proof_ref.strip()
    ]
    if unclarified and not locked_or_settled:
        st.markdown("---")
        st.subheader("1.3. Bổ sung chứng từ thiếu (`NEEDS_CLARIFICATION` → `VALID`)")
        target_id = st.selectbox(
            "Chọn giao dịch cần bổ sung chứng từ",
            options=[tx.tx_id for tx in unclarified],
            key="clarify_tx_id",
        )
        new_proof = st.text_input(
            "Mã/tên tệp chứng từ đối chiếu (proof_ref)",
            placeholder="vd: coffee_receipt_04.jpg",
            key="clarify_proof_ref",
        )
        if st.button("Xác nhận bổ sung chứng từ", key="btn_clarify_tx"):
            if not new_proof.strip():
                st.error("Vui lòng nhập mã chứng từ `proof_ref` trước khi xác nhận.")
            else:
                missing_after: list[str] = []

                def _fix_proof(target_ledger: TripLedger) -> None:
                    for item in target_ledger.transactions:
                        if item.tx_id == target_id:
                            item.proof_ref = new_proof.strip()
                            remaining = item.missing_required_fields
                            missing_after.extend(remaining)
                            item.status = (
                                TxStatus.NEEDS_CLARIFICATION
                                if remaining
                                else TxStatus.VALID
                            )
                            break

                ok, msg = _apply_ledger_edit(
                    ledger,
                    actor=actor,
                    reason=f"Bổ sung chứng từ cho {target_id}",
                    edit_fn=_fix_proof,
                )
                if ok and missing_after:
                    _set_flash(
                        "warning",
                        f"Đã lưu proof_ref cho {target_id}, nhưng vẫn giữ NEEDS_CLARIFICATION vì còn thiếu: {', '.join(missing_after)}.",
                    )
                else:
                    _set_flash("success" if ok else "error", msg)
                st.rerun()

    st.markdown("---")
    st.subheader("1.4. Thêm giao dịch mới (Expense / Refund)")
    if locked_or_settled:
        st.info("Sổ đã khóa hoặc đã quyết toán. Không thể thêm giao dịch mới.")
        return

    active_ids = ledger.active_participant_ids()
    names = _participant_name_map(ledger)
    tx_type_str = st.radio(
        "Loại giao dịch",
        options=[TxType.EXPENSE.value, TxType.REFUND.value],
        horizontal=True,
        key="new_tx_type",
    )
    tx_type = TxType(tx_type_str)

    if tx_type == TxType.EXPENSE:
        c1, c2, c3 = st.columns([1, 2, 1.3])
        tx_id = c1.text_input("Mã giao dịch", value=_next_tx_id(ledger), key="exp_tx_id")
        title = c2.text_input("Mô tả khoản chi", placeholder="vd: Tiền ăn trưa", key="exp_title")
        payer_id = c3.selectbox(
            "Người trả tiền (payer_id)",
            options=active_ids,
            format_func=lambda pid: f"{names.get(pid, pid)} ({pid})",
            key="exp_payer",
        )

        c4, c5, c6 = st.columns([1.2, 1.2, 1.6])
        discount_amount = int(
            c4.number_input(
                f"Giảm giá ({ledger.currency})",
                min_value=0,
                step=10_000,
                value=0,
                key="exp_discount",
            )
        )
        discount_rule_str = c5.selectbox(
            "Quy tắc giảm giá",
            options=[DiscountRule.PROPORTIONAL.value, DiscountRule.EQUAL.value],
            key="exp_discount_rule",
        )
        proof_ref = c6.text_input(
            "Chứng từ (để trống → NEEDS_CLARIFICATION)",
            placeholder="vd: receipt_04.jpg",
            key="exp_proof",
        )
        notes = st.text_input("Ghi chú (tùy chọn)", key="exp_notes")

        st.markdown("**Chi tiết dòng món (`LineItems`)**")
        item_name, split_type, item_amount, weights_map = _build_line_item_inputs(ledger)

        b1, b2 = st.columns([1, 1])
        if b1.button("➕ Thêm dòng món vào danh sách tạm", key="btn_stage_item"):
            if _tx_id_exists(ledger, tx_id):
                st.error(f"Mã giao dịch '{tx_id.strip()}' đã tồn tại trong sổ.")
            elif not item_name or not weights_map:
                st.error("Cần nhập tên món và chọn ít nhất 1 người hưởng có trọng số > 0.")
            else:
                try:
                    staged_item = LineItem(
                        item_id=_next_item_id(ledger, st.session_state["staged_line_items"]),
                        item_name=item_name,
                        amount=item_amount,
                        split_type=split_type,
                        weights_map=weights_map,
                    )
                except (ValueError, TypeError) as exc:
                    st.error(str(exc))
                else:
                    st.session_state["staged_line_items"].append(staged_item)
                    st.rerun()

        if st.session_state["staged_line_items"] and b2.button(
            "Xóa danh sách món tạm", key="btn_clear_staged"
        ):
            st.session_state["staged_line_items"] = []
            st.rerun()

        if st.session_state["staged_line_items"]:
            st.caption("Danh sách món đang chờ lưu cùng giao dịch:")
            st.dataframe(
                [li.to_dict() for li in st.session_state["staged_line_items"]],
                use_container_width=True,
            )

        if st.button("Lưu giao dịch EXPENSE", type="primary", key="btn_save_expense"):
            clean_tx_id = tx_id.strip()
            clean_title = title.strip()
            if not clean_tx_id or not clean_title:
                st.error("Cần nhập đầy đủ mã giao dịch và mô tả khoản chi.")
                return
            if _tx_id_exists(ledger, clean_tx_id):
                st.error(f"Mã giao dịch '{clean_tx_id}' đã tồn tại trong sổ.")
                return

            items = list(st.session_state["staged_line_items"])
            if not items:
                if not item_name or not weights_map:
                    st.error("Vui lòng nhập tên món và chọn ít nhất 1 người hưởng.")
                    return
                try:
                    items = [
                        LineItem(
                            item_id=_next_item_id(
                                ledger, st.session_state["staged_line_items"]
                            ),
                            item_name=item_name,
                            amount=item_amount,
                            split_type=split_type,
                            weights_map=weights_map,
                        )
                    ]
                except (ValueError, TypeError) as exc:
                    st.error(str(exc))
                    return

            gross_total = sum(li.amount for li in items)
            if discount_amount > gross_total:
                st.error("Số tiền giảm giá không được vượt quá tổng tiền món.")
                return

            clean_proof = proof_ref.strip()
            try:
                new_tx = Transaction(
                    tx_id=clean_tx_id,
                    tx_type=TxType.EXPENSE,
                    title=clean_title,
                    gross_amount=gross_total,
                    proof_ref=clean_proof,
                    status=TxStatus.VALID if clean_proof else TxStatus.NEEDS_CLARIFICATION,
                    payer_id=payer_id,
                    discount_amount=discount_amount,
                    discount_rule=DiscountRule(discount_rule_str),
                    line_items=items,
                    notes=notes.strip(),
                )
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
                return

            def _append_expense(target_ledger: TripLedger) -> None:
                target_ledger.transactions.append(new_tx)

            ok, msg = _apply_ledger_edit(
                ledger,
                actor=actor,
                reason=f"Thêm khoản chi {new_tx.tx_id}",
                edit_fn=_append_expense,
            )
            if ok:
                st.session_state["staged_line_items"] = []
            _set_flash("success" if ok else "error", msg)
            st.rerun()
    else:
        expense_ids = [
            tx.tx_id for tx in ledger.transactions if tx.tx_type == TxType.EXPENSE
        ]
        if not expense_ids:
            st.warning("Chưa có giao dịch EXPENSE nào để gắn khoản hoàn tiền (REFUND).")
            return
        c1, c2, c3 = st.columns([1, 2, 1.3])
        tx_id = c1.text_input("Mã giao dịch", value=_next_tx_id(ledger), key="ref_tx_id")
        title = c2.text_input("Mô tả khoản hoàn tiền", placeholder="vd: Hoàn tiền cọc phòng", key="ref_title")
        parent_tx_id = c3.selectbox("Thuộc khoản chi gốc (parent_tx_id)", options=expense_ids, key="ref_parent")

        c4, c5, c6 = st.columns([1.3, 1.2, 1.5])
        refund_recipient_id = c4.selectbox(
            "Người thực tế nhận hoàn",
            options=active_ids,
            format_func=lambda pid: f"{names.get(pid, pid)} ({pid})",
            key="ref_recipient",
        )
        gross_amount = int(
            c5.number_input(
                f"Số tiền hoàn ({ledger.currency})",
                min_value=1,
                step=10_000,
                value=100_000,
                key="ref_amount",
            )
        )
        proof_ref = c6.text_input(
            "Chứng từ hoàn tiền (để trống → NEEDS_CLARIFICATION)",
            placeholder="vd: bank_refund_04.png",
            key="ref_proof",
        )
        notes = st.text_input("Ghi chú (tùy chọn)", key="ref_notes")

        if st.button("Lưu giao dịch REFUND", type="primary", key="btn_save_refund"):
            clean_tx_id = tx_id.strip()
            clean_title = title.strip()
            if not clean_tx_id or not clean_title:
                st.error("Cần nhập đầy đủ mã giao dịch và mô tả khoản hoàn tiền.")
                return
            if _tx_id_exists(ledger, clean_tx_id):
                st.error(f"Mã giao dịch '{clean_tx_id}' đã tồn tại trong sổ.")
                return

            clean_proof = proof_ref.strip()
            try:
                new_tx = Transaction(
                    tx_id=clean_tx_id,
                    tx_type=TxType.REFUND,
                    title=clean_title,
                    gross_amount=gross_amount,
                    proof_ref=clean_proof,
                    status=TxStatus.VALID if clean_proof else TxStatus.NEEDS_CLARIFICATION,
                    refund_recipient_id=refund_recipient_id,
                    parent_tx_id=parent_tx_id,
                    discount_amount=0,
                    line_items=[],
                    notes=notes.strip(),
                )
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
                return

            def _append_refund(target_ledger: TripLedger) -> None:
                target_ledger.transactions.append(new_tx)

            ok, msg = _apply_ledger_edit(
                ledger,
                actor=actor,
                reason=f"Thêm khoản hoàn tiền {new_tx.tx_id}",
                edit_fn=_append_refund,
            )
            _set_flash("success" if ok else "error", msg)
            st.rerun()


def _render_tab2_allocations(ledger: TripLedger, actor: str) -> None:
    st.subheader("2.1. Tùy chỉnh quy tắc phân bổ giảm giá")
    discounted_expenses = [
        tx
        for tx in ledger.transactions
        if tx.tx_type == TxType.EXPENSE and tx.discount_amount > 0
    ]
    locked_or_settled = ledger.approval_state.workflow_state in (
        WorkflowState.LOCKED,
        WorkflowState.SETTLED,
    )

    if not discounted_expenses:
        st.caption("Không có khoản chi nào áp dụng giảm giá.")
    else:
        for tx in discounted_expenses:
            c1, c2 = st.columns([2.2, 1.3])
            c1.write(
                f"**{tx.tx_id}** — {tx.title} (Giảm `{_format_vnd(tx.discount_amount)}`, hiện tại: `{tx.discount_rule.value}`)"
            )
            options = [DiscountRule.PROPORTIONAL.value, DiscountRule.EQUAL.value]
            selected_rule = c2.selectbox(
                f"Quy tắc giảm giá {tx.tx_id}",
                options=options,
                index=options.index(tx.discount_rule.value),
                disabled=locked_or_settled,
                key=f"rule_select_{tx.tx_id}",
            )
            if selected_rule != tx.discount_rule.value and not locked_or_settled:
                new_rule = DiscountRule(selected_rule)

                def _update_rule(target_ledger: TripLedger, tid: str = tx.tx_id, r: DiscountRule = new_rule) -> None:
                    for item in target_ledger.transactions:
                        if item.tx_id == tid:
                            item.discount_rule = r
                            break

                ok, msg = _apply_ledger_edit(
                    ledger,
                    actor=actor,
                    reason=f"Đổi quy tắc giảm giá {tx.tx_id} sang {new_rule.value}",
                    edit_fn=_update_rule,
                )
                _set_flash("success" if ok else "error", msg)
                st.rerun()

    st.markdown("---")
    st.subheader("2.2. Bảng giải trình chi tiết từng người theo giao dịch")
    allocations, alloc_err = _safe_compute_allocations(ledger)
    if alloc_err or allocations is None:
        st.warning(f"Chưa thể tính bảng phân bổ: `{alloc_err}`")
    else:
        try:
            breakdown_rows = build_member_breakdown_rows(ledger, allocations)
        except NotImplementedError:
            breakdown_rows = _fallback_breakdown_rows(ledger, allocations)
            st.caption(
                "Hiển thị bảng giải trình dự phòng (đang chờ `src/reporting.py` hoàn thiện)."
            )
        st.dataframe(breakdown_rows, use_container_width=True)

    with st.expander("Truy vết chi tiết từng dòng món (LineItems) & chứng từ"):
        line_rows = [
            {
                "tx_id": tx.tx_id,
                "payer_id": tx.payer_id,
                "proof_ref": tx.proof_ref,
                "item_id": li.item_id,
                "item_name": li.item_name,
                "split_type": li.split_type.value,
                "amount": li.amount,
                "weights_map": str(li.weights_map),
            }
            for tx in ledger.transactions
            if tx.tx_type == TxType.EXPENSE
            for li in tx.line_items
        ]
        st.dataframe(line_rows, use_container_width=True)

    st.markdown("---")
    st.subheader("2.3. Dự kiến số dư ròng trước khi chốt sổ")
    balances, bal_err = _safe_compute_balances(ledger)
    if bal_err or balances is None:
        st.warning(f"Chưa thể tính số dư ròng dự kiến: `{bal_err}`")
        return

    try:
        summary_rows = build_summary_rows(ledger, balances)
    except NotImplementedError:
        summary_rows = _fallback_summary_rows(ledger, balances, allocations)
    st.dataframe(summary_rows, use_container_width=True)

    total_net = sum(balances.values())
    if total_net == 0:
        st.success(
            "Kiểm tra bất biến: Σ NetBalance = 0 VND ✓ (Số liệu tạm tính — chỉ chốt chính thức sau khi đạt 100% đồng thuận ở Tab 3)."
        )
    else:
        st.error(f"Cảnh báo bất biến: Σ NetBalance = {total_net:,} VND != 0.")


def _render_tab3_agreement_gate(
    ledger: TripLedger, actor: str, issues: list[Any] | None
) -> None:
    st.subheader("3.1. Tiến trình Cổng đồng thuận (Agreement Gate)")
    state = ledger.approval_state.workflow_state
    stages = [
        WorkflowState.DRAFT,
        WorkflowState.PENDING_REVIEW,
        WorkflowState.DISPUTED,
        WorkflowState.LOCKED,
        WorkflowState.SETTLED,
    ]
    stage_cols = st.columns(len(stages))
    for idx, st_stage in enumerate(stages):
        label = STATE_LABELS[st_stage]
        if st_stage == state:
            stage_cols[idx].success(f"**{label}**")
        else:
            stage_cols[idx].info(label)

    controller = WorkflowController(ledger)
    try:
        summary = controller.get_approval_summary()
        st.caption(
            f"Phiên bản hiện tại: `v{summary['version']}` | "
            f"Đã đồng ý: `{summary['approved_count']}/{summary['total_active']}` | "
            f"Chờ duyệt: `{summary['pending_members']}` | "
            f"Khiếu nại: `{summary['disputed_members']}`"
        )
    except NotImplementedError as exc:
        st.info(f"Đang chờ module Agreement Gate (`src/workflow_controller.py`): `{exc}`")

    st.markdown("---")
    if state == WorkflowState.DRAFT:
        st.subheader("3.2. Gửi bảng chia để cả nhóm rà soát")
        balances, bal_err = _safe_compute_balances(ledger)
        if bal_err:
            st.warning(f"Lưu ý trước khi gửi duyệt: `{bal_err}`")
        if st.button(
            "Gửi nhóm duyệt (DRAFT → PENDING_REVIEW)",
            type="primary",
            key="btn_submit_review",
        ):
            try:
                controller.submit_for_review(
                    actor=actor,
                    validation_issues=issues,
                    net_balances=balances,
                )
                _set_flash("success", "Đã mở Cổng đồng thuận (PENDING_REVIEW).")
                st.rerun()
            except (NotImplementedError, WorkflowError) as exc:
                st.error(f"Không thể gửi duyệt: {exc}")

    elif state in (WorkflowState.PENDING_REVIEW, WorkflowState.DISPUTED):
        st.subheader("3.2. Phiếu rà soát từng thành viên")
        active_ids = ledger.active_participant_ids()
        names = _participant_name_map(ledger)
        tx_options = ["(Toàn bộ sổ)", *(tx.tx_id for tx in ledger.transactions)]
        cols = st.columns(max(1, len(active_ids)))

        for idx, pid in enumerate(active_ids):
            decision = ledger.approval_state.approvals.get(pid, ApprovalDecision.PENDING)
            with cols[idx]:
                st.markdown(f"**{names.get(pid, pid)}** (`{pid}`)")
                st.write(DECISION_BADGES.get(decision, decision.value))
                comment = st.text_input(
                    "Nhận xét / Lý do khiếu nại",
                    key=f"gate_reason_{pid}",
                    placeholder="Bắt buộc nếu bấm Khiếu nại",
                )
                dispute_tx = st.selectbox(
                    "Giao dịch liên quan",
                    options=tx_options,
                    key=f"gate_tx_{pid}",
                )
                b_app, b_disp = st.columns(2)
                if b_app.button(
                    "Đồng ý",
                    key=f"btn_approve_{pid}",
                    disabled=(state != WorkflowState.PENDING_REVIEW),
                    use_container_width=True,
                ):
                    try:
                        controller.record_approval(pid, comment=comment)
                        _set_flash("success", f"{names.get(pid, pid)} đã xác nhận APPROVED.")
                        st.rerun()
                    except (NotImplementedError, WorkflowError) as exc:
                        st.error(str(exc))

                if b_disp.button(
                    "Khiếu nại",
                    key=f"btn_dispute_{pid}",
                    use_container_width=True,
                ):
                    try:
                        linked_tx = None if dispute_tx == "(Toàn bộ sổ)" else dispute_tx
                        controller.raise_dispute(pid, reason=comment, tx_id=linked_tx)
                        _set_flash("warning", f"{names.get(pid, pid)} đã gửi khiếu nại (DISPUTED).")
                        st.rerun()
                    except (NotImplementedError, WorkflowError) as exc:
                        st.error(str(exc))

        st.markdown("---")
        c_lock, c_reopen = st.columns(2)
        with c_lock:
            st.markdown("**Khóa sổ quyết toán**")
            try:
                lock_ready = controller.can_lock()
            except NotImplementedError:
                lock_ready = False

            if st.button(
                "🔒 Khóa sổ quyết toán (PENDING_REVIEW → LOCKED)",
                type="primary",
                disabled=not lock_ready,
                key="btn_lock_ledger",
                use_container_width=True,
            ):
                try:
                    balances = compute_net_balances(ledger)
                    transfers = simplify_debts(balances)
                    controller.lock_ledger(actor=actor, transfers=transfers)
                    _set_flash(
                        "success",
                        f"Đã khóa sổ v{ledger.approval_state.version} và sinh {len(transfers)} lệnh chuyển khoản tối ưu.",
                    )
                    st.rerun()
                except (NotImplementedError, WorkflowError, ValueError) as exc:
                    st.error(f"Không thể khóa sổ: {exc}")

            if not lock_ready:
                st.caption("Chỉ mở khóa khi đang ở PENDING_REVIEW và 100% thành viên đã APPROVED.")

        with c_reopen:
            st.markdown("**Mở khóa để chỉnh sửa số liệu**")
            reopen_reason = st.text_input(
                "Lý do mở khóa chỉnh sửa",
                key="reopen_reason_input",
                placeholder="vd: Cập nhật món ăn / đổi quy tắc giảm giá",
            )
            if st.button(
                f"Mở khóa về DRAFT (v{ledger.approval_state.version + 1})",
                key="btn_reopen_edit",
                use_container_width=True,
            ):
                try:
                    controller.reopen_and_edit(actor=actor, reason=reopen_reason)
                    _set_flash(
                        "warning",
                        f"Đã mở khóa về DRAFT (v{ledger.approval_state.version}) và đặt lại phiếu duyệt.",
                    )
                    st.rerun()
                except (NotImplementedError, WorkflowError) as exc:
                    st.error(str(exc))
    else:
        st.subheader("3.2. Trạng thái phê duyệt đã khóa")
        st.success(
            f"Sổ đã được khóa đồng thuận 100% ở phiên bản `v{ledger.approval_state.version}` "
            f"(trạng thái `{state.value}`)."
        )

    st.markdown("---")
    st.subheader("3.3. Nhật ký kiểm toán (Audit Log)")
    try:
        audit_entries = controller.get_audit_log()
    except NotImplementedError as exc:
        st.info(f"Đang chờ module Audit Log (`src/workflow_controller.py`): `{exc}`")
        return
    if not audit_entries:
        st.caption("Chưa có sự kiện nào trong Audit Log.")
    else:
        st.dataframe([entry.to_dict() for entry in audit_entries], use_container_width=True)


def _render_tab4_settlement(ledger: TripLedger, actor: str) -> None:
    st.subheader("4.1. Bảng số dư ròng & Lệnh chuyển khoản tối ưu")
    state = ledger.approval_state.workflow_state
    if state not in (WorkflowState.LOCKED, WorkflowState.SETTLED):
        st.warning(
            "🔒 Quyết toán đang khóa — chỉ mở khi 100% thành viên đã xác nhận APPROVED và khóa sổ (`LOCKED`) ở Tab 3."
        )
        return

    balances, bal_err = _safe_compute_balances(ledger)
    if bal_err or balances is None:
        st.error(f"Lỗi tính số dư ròng: `{bal_err}`")
        return

    allocations, _ = _safe_compute_allocations(ledger)
    transfers = list(ledger.transfers)
    if not transfers and any(v != 0 for v in balances.values()):
        try:
            transfers = simplify_debts(balances)
        except (NotImplementedError, ValueError) as exc:
            st.error(f"Không thể tối ưu lệnh chuyển khoản: `{exc}`")
            return

    active_non_zero = sum(1 for v in balances.values() if v != 0)
    max_bound = max(0, active_non_zero - 1)
    m1, m2, m3 = st.columns(3)
    m1.metric("Kiểm tra Σ NetBalance", _format_vnd(sum(balances.values())))
    m2.metric("Số lệnh chuyển khoản", f"{len(transfers)} (≤ {max_bound})")
    m3.metric("Trạng thái quyết toán", state.value)

    try:
        summary_rows = build_summary_rows(ledger, balances)
    except NotImplementedError:
        summary_rows = _fallback_summary_rows(ledger, balances, allocations)
    st.dataframe(summary_rows, use_container_width=True)

    st.markdown("---")
    st.subheader("4.2. Danh sách lệnh chuyển khoản tối thiểu")
    controller = WorkflowController(ledger)
    names = _participant_name_map(ledger)

    if not transfers:
        st.info("Không cần chuyển khoản (tất cả thành viên đã cân bằng 0 VND).")
        if state == WorkflowState.LOCKED and st.button(
            "Đánh dấu đã quyết toán (SETTLED)", type="primary", key="btn_mark_settled_empty"
        ):
            try:
                controller.mark_settled(actor=actor)
                _set_flash("success", "Đã hoàn tất quyết toán chuyến đi (SETTLED).")
                st.rerun()
            except (NotImplementedError, WorkflowError) as exc:
                st.error(str(exc))
    else:
        for idx, tr in enumerate(transfers):
            c1, c2, c3 = st.columns([2.4, 1.2, 1.2])
            from_label = f"{names.get(tr.from_participant, tr.from_participant)} ({tr.from_participant})"
            to_label = f"{names.get(tr.to_participant, tr.to_participant)} ({tr.to_participant})"
            c1.write(f"**Lệnh #{idx + 1}:** {from_label} → {to_label} : `{_format_vnd(tr.amount)}`")
            c2.write("✅ Đã chuyển" if tr.paid else "⏳ Chờ chuyển")
            if state == WorkflowState.LOCKED and not tr.paid:
                if c3.button("Xác nhận đã chuyển", key=f"btn_pay_transfer_{idx}"):
                    try:
                        controller.mark_transfer_paid(actor=actor, transfer_index=idx)
                        _set_flash(
                            "success",
                            f"Đã xác nhận lệnh #{idx + 1}: {tr.from_participant} → {tr.to_participant}.",
                        )
                        st.rerun()
                    except (NotImplementedError, WorkflowError) as exc:
                        st.error(str(exc))

    st.markdown("---")
    st.subheader("4.3. Xuất báo cáo quyết toán")
    try:
        md_text = export_settlement_markdown(ledger, balances, transfers)
    except NotImplementedError:
        md_text = _fallback_settlement_markdown(ledger, balances, transfers)
        st.caption("Định dạng Markdown dự phòng (đang chờ `src/reporting.py` hoàn thiện).")

    st.markdown(md_text)
    st.download_button(
        label="Tải báo cáo quyết toán (.md)",
        data=md_text,
        file_name=f"settlement_v{ledger.approval_state.version}.md",
        mime="text/markdown",
        key="btn_download_md",
    )


def main() -> None:
    st.set_page_config(
        page_title="Topic 9 — Settling Shared Trip Expenses",
        page_icon="🧾",
        layout="wide",
    )
    init_session_state()
    ledger: TripLedger = st.session_state["ledger"]

    actor = _render_sidebar(ledger)
    issues, validate_err = _safe_validate(ledger)
    _render_header(ledger, issues)

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "1. Sổ chứng từ & Nhập liệu",
            "2. Giải trình phân bổ",
            "3. Cổng đồng thuận & Audit Log",
            "4. Quyết toán & Chuyển khoản",
        ]
    )

    with tab1:
        _render_tab1_ledger(ledger, actor, issues, validate_err)
    with tab2:
        _render_tab2_allocations(ledger, actor)
    with tab3:
        _render_tab3_agreement_gate(ledger, actor, issues)
    with tab4:
        _render_tab4_settlement(ledger, actor)


if __name__ == "__main__":
    main()
