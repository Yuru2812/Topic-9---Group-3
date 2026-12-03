# Báo Cáo Dự Án: Chủ Đề 9 — Settling Shared Trip Expenses

> **Môn học:** CSC10014 – Tư duy tính toán (Computational Thinking)  
> **Nhóm thực hiện:** Nhóm 3 (06 thành viên)  
> **Repository GitHub:** https://github.com/Yuru2812/Topic-9---Group-3  
> **Live Web App (Streamlit):** *(Cập nhật link sau khi deploy ở Giai đoạn 3)*

---

## 1. Group Member, Contribution

*(Nội dung chi tiết xem thêm tại [docs/01_Group_Contribution.md](01_Group_Contribution.md))*

| STT | MSSV | Họ và tên | Vai trò chính | Nhánh GitHub | Công việc & Sản phẩm phụ trách | Tỷ lệ đóng góp |
| :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| 1 | `25127020` | **Nguyễn Phi Bảo Bình** | Trưởng nhóm · Kiến trúc Workflow & Cổng đồng thuận | `feature/m01-workflow-controller` | Khởi tạo khung repo & hợp đồng dữ liệu trên `main`; cài đặt `src/workflow_controller.py` & `tests/test_workflow_controller.py` (23 unit tests); viết Mục 1 & Mục 2 (`Problem Definition`); review PR & điều phối nhóm. | **16,67%** |
| 2 | `25127062` | **Nguyễn Minh Huy** | Thuật toán cốt lõi & Bất biến toán học | `feature/m06-settlement-engine` | Cài đặt `src/settlement_engine.py`; viết Pseudocode & chứng minh bất biến trong Mục 6. | **16,67%** |
| 3 | `25127427` | **Trương Cẩm Tú Nga** | Abstraction (Data Schema) & Chủ trì Báo cáo | `feature/m05-schema` | Thiết kế Schema 5 thực thể (`src/models.py`), `src/reporting.py`; viết Mục 5 (`Abstraction`); chủ trì biên tập & xuất `Report.pdf`. | **16,67%** |
| 4 | `25127373` | **Nguyễn Nhật Thùy Khanh** | Flowchart trực quan & Giao diện Web Streamlit | `feature/m02-streamlit-ui` | Vẽ Flowchart & State Diagram; xây dựng giao diện 4 tab `app.py`; deploy Streamlit Cloud & chụp ảnh demo. | **16,67%** |
| 5 | `25127301` | **Đậu Cao Dũng** | Dry-run Trace, Edge Cases & QA | `feature/m03-tests-qa` | Thực hiện Dry-run Trace tay An–Bình–Chi; hoàn thiện `tests/test_settlement.py`; QA toàn văn `Report.pdf`. | **16,67%** |
| 6 | `25127366` | **Nguyễn Diệp Vĩnh Khang** | Decomposition, Pattern Recognition & Validator | `feature/m04-input-validator` | Tạo `data/sample_trip.json`, cài đặt `src/validator.py`; viết Mục 3 (`Decomposition`) & Mục 4 (`Pattern Recognition`). | **16,65%** |
| **Tổng** | | | **06 thành viên** | | **Đủ 06 mục `Report.pdf` + Web App Streamlit + Bộ test `pytest`** | **100,00%** |

> **Vòng review PR chéo đã thống nhất:** Bình kiểm Dũng (`PR #5`) · Dũng kiểm Huy (`PR #6`) · Huy kiểm Khang (`PR #2`) · Khang kiểm Nga (`PR #3`) · Nga kiểm Khanh (`PR #4`) · Khanh kiểm Bình (`PR #1`).

---

## 2. Problem Definition

*(Nội dung đầy đủ đã hoàn thiện tại [docs/02_Problem_Definition.md](02_Problem_Definition.md) — M05 Nga copy trực tiếp vào bản xuất `Report.pdf`)*

### 2.1. Bối cảnh & Khoảng cách trạng thái
* **Current State:** Hóa đơn và ảnh chuyển khoản gửi rải rác trong group chat; người giữ sổ tính thủ công dễ nhầm lẫn giữa người trả hộ (`An`, `Chi`), người nhận hoàn tiền (`Bình`), trọng số đêm ở (`2:1:1`), món riêng/chung và giảm giá (`40,000đ`); thiếu bước xác nhận đồng thuận trước khi chốt nợ.
* **Desired State:** Chuẩn hóa dữ liệu chat thành sổ cái có mã chứng từ (`proof_ref`), tính toán chính xác đến `0đ` sai số, buộc cả nhóm rà soát & đồng thuận qua Agreement Gate rồi mới khóa sổ và xuất tối đa `N - 1` lệnh chuyển khoản tối ưu.

### 2.2. Tóm tắt 4 yếu tố bắt buộc (W01–W02)
1. **Identify Stakeholders:** Người giữ sổ (Record-keeper), Thành viên chuyến đi (`An`, `Bình`, `Chi`), Người chi hộ (Payers), Người nhận hoàn (Refund Recipients), Giảng viên & Trợ giảng (Evaluators).
2. **Clarify Objectives:** `O1` Chuẩn hóa 100% chứng từ chat (chặn `NEEDS_CLARIFICATION`); `O2` Chia chính xác trọng số/line-item/giảm giá (`0đ` sai số); `O3` Hạch toán đúng Refund lệch người chi; `O4` 100% đồng thuận + `Audit Log` trước khi khóa sổ; `O5` Tối ưu `≤ N - 1` lệnh CK và giữ bất biến $\sum \text{NetBalance} = 0$; `O6` Kiểm thử tự động `pytest` 100% pass trên ca chuẩn và ca biên.
3. **Define Inputs & Expected Outputs:** Input gồm thành viên, chứng từ chat (`proof_ref`), giao dịch `EXPENSE`/`REFUND`, `LineItems`/`weights_map`, quy tắc giảm giá (`PROPORTIONAL`/`EQUAL`), và phản hồi duyệt; Output gồm trạng thái kiểm tra chứng từ, bảng giải trình từng người, bảng `NetBalance`, `Audit Log` và danh sách lệnh chuyển khoản tối ưu.
4. **State Constraints:** Số nguyên VND; $\sum \text{NetBalance} = 0$; không thể `submit_for_review` khi còn `NEEDS_CLARIFICATION` hoặc thiếu `proof_ref`; không thể `lock_ledger` khi chưa đủ `100% APPROVED`; sửa số liệu sau khi gửi duyệt buộc tăng `version`, ghi `Audit Log` và reset mọi phiếu duyệt về `PENDING`; đã `LOCKED`/`SETTLED` thì bất biến.

---

## 3. Decomposition

<!-- TODO(M04 - Khang): Vẽ cây phân rã (D1..D5), bảng Xử lý & Đầu ra, quan hệ và điều kiện chuyển bước -->

---

## 4. Pattern Recognition

<!-- TODO(M04 - Khang): Trình bày các mẫu lặp lại (P1..P6), quy tắc dùng chung và ngoại lệ cần giữ -->

---

## 5. Abstraction

<!-- TODO(M05 - Nga): Trình bày thông tin loại bỏ vs giữ lại, Schema 5 thực thể, JSON minh họa và công thức NetBalance -->

---

## 6. Demo Application

### 6.1. Workflow Flowchart & State Machine
<!-- TODO(M02 - Khanh): Chèn sơ đồ Flowchart tổng thể và State Diagram Cổng đồng thuận -->

### 6.2. Core Algorithm & Pseudocode
<!-- TODO(M06 - Huy): Chèn Pseudocode thuật toán chia trọng số, Largest Remainder, NetBalance và Greedy Matching -->

### 6.3. Dry-run Verification & Edge Cases
<!-- TODO(M03 - Dũng): Chèn bảng trace tay số liệu An–Bình–Chi, biến thể Equal/Chi có ăn và ma trận Edge Cases + kết quả pytest -->

### 6.4. Streamlit Web Application Screenshots
<!-- TODO(M02 - Khanh & M05 - Nga): Chèn ảnh chụp 4 tab giao diện Streamlit đang chạy thực tế -->
