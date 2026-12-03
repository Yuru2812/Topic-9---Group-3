"""Streamlit Web App skeleton for Topic 9: Settling Shared Trip Expenses.

Phụ trách chính: M02 - Nguyễn Nhật Thùy Khanh (nhánh feature/m02-streamlit-ui).
"""

from __future__ import annotations

from pathlib import Path
import streamlit as st

from src.models import DiscountRule, load_ledger_from_json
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

SAMPLE_PATH = Path(__file__).parent / "data" / "sample_trip.json"


def init_session_state() -> None:
    if "ledger" not in st.session_state:
        st.session_state["ledger"] = load_ledger_from_json(SAMPLE_PATH)


def main() -> None:
    st.set_page_config(
        page_title="Topic 9 — Settling Shared Trip Expenses",
        page_icon="🧾",
        layout="wide",
    )
    init_session_state()
    ledger = st.session_state["ledger"]

    st.title("🧾 Quyết toán chi phí chuyến đi chung — Nhóm 3 (Chủ đề 9)")
    st.caption(
        f"Chuyến đi: **{ledger.trip_name}** | Trạng thái: `{ledger.approval_state.workflow_state.value}` | Phiên bản: `v{ledger.approval_state.version}`"
    )

    with st.sidebar:
        st.header("Điều khiển dữ liệu")
        if st.button("Tải lại dữ liệu mẫu Chủ đề 9", use_container_width=True):
            st.session_state["ledger"] = load_ledger_from_json(SAMPLE_PATH)
            st.rerun()
        st.markdown("---")
        st.write("**Thành viên:**", ", ".join(ledger.active_participant_ids()))

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "1. Sổ chứng từ & Nhập liệu",
            "2. Giải trình phân bổ",
            "3. Cổng đồng thuận & Audit Log",
            "4. Quyết toán & Chuyển khoản",
        ]
    )

    with tab1:
        st.subheader("Danh sách chứng từ đã chuẩn hóa")
        st.dataframe([t.to_dict() for t in ledger.transactions], use_container_width=True)
        try:
            issues = validate_ledger(ledger)
            if issues:
                st.warning(f"Phát hiện {len(issues)} vấn đề cần làm rõ.")
                st.dataframe([i.__dict__ for i in issues], use_container_width=True)
            else:
                st.success("Tất cả chứng từ đều hợp lệ.")
        except NotImplementedError as exc:
            st.info(f"Đang chờ module kiểm tra đầu vào: `{exc}`")

        # TODO(M02 - Khanh): Thêm form nhập Expense / Refund mới và nút đổi DiscountRule.

    with tab2:
        st.subheader("Chi tiết phần chia từng người theo món & giảm giá")
        st.caption(
            f"Quy tắc giảm giá hiện tại trên TX03: `{DiscountRule.PROPORTIONAL.value}` (có thể hỗ trợ chuyển sang `{DiscountRule.EQUAL.value}`)."
        )
        try:
            allocations = compute_allocations(ledger)
            rows = build_member_breakdown_rows(ledger, allocations)
            st.dataframe(rows, use_container_width=True)
        except NotImplementedError as exc:
            st.info(f"Đang chờ module tính toán / báo cáo: `{exc}`")

    with tab3:
        st.subheader("Cổng đồng thuận nhóm (Agreement Gate)")
        controller = WorkflowController(ledger)
        try:
            summary = controller.get_approval_summary()
            st.json(summary)
        except (NotImplementedError, WorkflowError) as exc:
            st.info(f"Đang chờ module Agreement Gate: `{exc}`")

        # TODO(M02 - Khanh): Thêm nút Gửi duyệt, nút Approved / Disputed cho từng người và hiển thị Audit Log.

    with tab4:
        st.subheader("Bảng số dư ròng & Lệnh chuyển khoản tối ưu")
        try:
            balances = compute_net_balances(ledger)
            transfers = simplify_debts(balances)
            summary_rows = build_summary_rows(ledger, balances)
            st.dataframe(summary_rows, use_container_width=True)
            st.markdown(export_settlement_markdown(ledger, balances, transfers))
        except NotImplementedError as exc:
            st.info(f"Đang chờ module quyết toán: `{exc}`")


if __name__ == "__main__":
    main()
