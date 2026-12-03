# Báo Cáo Dự Án: Chủ Đề 9 — Settling Shared Trip Expenses

> **Môn học:** CSC10014 – Tư duy tính toán (Computational Thinking)  
> **Nhóm thực hiện:** Nhóm 3  
> **Repository GitHub:** https://github.com/Yuru2812/Topic-9---Group-3  
> **Live Web App (Streamlit):** *(Cập nhật link sau khi deploy ở Giai đoạn 3)*

---

## 1. Group Member, Contribution

<!-- TODO(M01 - Bình): Điền bảng đóng góp 6 thành viên, link commit/PR minh chứng và Logbook -->

---

## 2. Problem Definition

<!-- TODO(M01 - Bình): Hoàn thiện đủ 4 yếu tố: Identify Stakeholders, Clarify Objectives, Define Inputs & Expected Outputs, State Constraints + FR/NFR -->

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

Sơ đồ luồng tổng thể dưới đây được thiết kế khớp 1–1 từng nhánh rẽ `if/else` với bộ kiểm tra đầu vào (`src/validator.py`), thuật toán tính toán lõi (`src/settlement_engine.py`, Mục 6.2) và máy trạng thái Cổng đồng thuận (`src/workflow_controller.py`).

![Workflow Flowchart](images/workflow_flowchart.png)

```mermaid
flowchart TD
    S(["Bắt đầu"]) --> I["1. Thu thập & chuẩn hóa chứng từ từ Group Chat<br/>(participants, EXPENSE / REFUND, proof_ref, line_items)"]
    I --> V{"Mọi tx có proof_ref, status == VALID<br/>và hợp lệ toàn cục?"}
    V -- "Không (NEEDS_CLARIFICATION / ERROR)" --> V1["Đánh dấu NEEDS_CLARIFICATION / ERROR<br/>& yêu cầu người đăng bổ sung"] --> I
    V -- "Có" --> L["2. Khởi tạo paid, refund_received, fair_share = 0<br/>Duyệt từng giao dịch tx"]
    L --> T{"tx.tx_type?"}
    T -- "REFUND" --> R1["refund_received[refund_recipient_id] += gross_amount"]
    T -- "EXPENSE" --> E1["paid[payer_id] += gross_amount - discount_amount<br/>gross_share = sum(AllocateLargestRemainder(item.amount, item.weights_map))"]
    E1 --> REF{"refund_total > 0<br/>(có REFUND trỏ parent_tx_id)?"}
    REF -- "Có" --> E2["gross_share = AllocateLargestRemainder(gross_amount - refund_total, gross_share)"]
    REF -- "Không" --> DISC{"tx.discount_rule?"}
    E2 --> DISC
    DISC -- "PROPORTIONAL" --> DP["discount_share = AllocateLargestRemainder(discount_amount, gross_share)"]
    DISC -- "EQUAL" --> DE["eligible = {p: 1 | gross_share[p] > 0}<br/>discount_share = AllocateLargestRemainder(discount_amount, eligible)"]
    DE --> NEG{"Có p nào<br/>discount_share[p] > gross_share[p]?"}
    NEG -- "Có" --> ERR_NEG["Lỗi: Equal discount làm net_share âm"] --> I
    NEG -- "Không" --> FS["fair_share[p] += gross_share[p] - discount_share[p]"]
    DP --> FS
    FS --> NET["3. NetBalance[p] = Paid[p] - RefundReceived[p] - FairShare[p]"]
    R1 --> NET
    NET --> INV{"Kiểm tra bất biến:<br/>SUM(NetBalance[p]) == 0?"}
    INV -- "Sai" --> ERR_INV["Lỗi bất biến bảo toàn tiền"] --> I
    INV -- "Đúng (= 0)" --> GATE["4. Mở Cổng đồng thuận (DRAFT -> PENDING_REVIEW, version v)"]
    GATE --> AP{"100% thành viên APPROVED?"}
    AP -- "Có >= 1 DISPUTED" --> D1["Mở khóa sửa (-> DRAFT):<br/>version += 1, reset duyệt PENDING & ghi Audit Log"] --> I
    AP -- "Còn PENDING" --> GATE
    AP -- "100% APPROVED" --> LOCK["5. Khóa sổ (LOCKED) & 6. Greedy Matching<br/>Xuất <= N - 1 lệnh CK -> Xác nhận đã trả -> SETTLED"]
    LOCK --> END(["Kết thúc"])
```

#### State Machine Cổng Đồng Thuận (`WorkflowController`)

![Agreement Gate State Diagram](images/agreement_state_diagram.png)

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> PENDING_REVIEW: "submit_for_review() [100% VALID & SUM(NetBalance) == 0]"
    PENDING_REVIEW --> PENDING_REVIEW: "record_approval() [< 100% APPROVED]"
    PENDING_REVIEW --> DISPUTED: "raise_dispute(reason) [Ghi Audit Log]"
    DISPUTED --> DISPUTED: "raise_dispute(reason) [Thêm khiếu nại]"
    DISPUTED --> DRAFT: "reopen_and_edit() [version++, reset PENDING, Audit Log]"
    PENDING_REVIEW --> DRAFT: "reopen_and_edit() [version++, reset PENDING, Audit Log]"
    PENDING_REVIEW --> LOCKED: "lock_ledger() [can_lock() == True, 100% APPROVED]"
    LOCKED --> LOCKED: "mark_transfer_paid(i) [Còn lệnh CK chưa trả]"
    LOCKED --> SETTLED: "mark_transfer_paid() [lệnh cuối] / mark_settled()"
    SETTLED --> [*]
```

#### Đối chiếu nhánh sơ đồ với module mã nguồn

| Nhánh / Trạng thái trong sơ đồ | Module & Hàm xử lý | Mục tiêu đảm bảo |
| :--- | :--- | :--- |
| Kiểm tra `proof_ref`, `LineItem`, `REFUND` hợp lệ | `src/validator.py`: `validate_transaction()`, `validate_ledger()` | Chặn chứng từ thiếu thông tin (`NEEDS_CLARIFICATION` / `ERROR`) trước khi tính chia |
| Phân bổ `LineItem`, co giãn `REFUND`, `DiscountRule` & `Largest Remainder` | `src/settlement_engine.py`: `allocate_with_largest_remainder()`, `allocate_discount()`, `compute_allocations()` | Chia đúng trọng số, không lệch tiền lẻ (`0đ` sai số), tách riêng `payer_id` và `refund_recipient_id` |
| Tính `NetBalance`, kiểm tra bất biến & `Greedy Matching` | `src/settlement_engine.py`: `compute_net_balances()`, `simplify_debts()` | Bảo toàn $\sum \text{NetBalance} = 0$, tối ưu $\le N - 1$ lệnh chuyển khoản |
| Chuyển trạng thái Cổng đồng thuận & `Audit Log` | `src/workflow_controller.py`: `WorkflowController` (`submit_for_review`, `record_approval`, `raise_dispute`, `reopen_and_edit`, `lock_ledger`, `mark_transfer_paid`, `mark_settled`) | Mọi thay đổi sau khi gửi duyệt đều tăng `version`, ghi `Audit Log` và reset phiếu duyệt về `PENDING` |

### 6.2. Core Algorithm & Pseudocode
<!-- TODO(M06 - Huy): Chèn Pseudocode thuật toán chia trọng số, Largest Remainder, NetBalance và Greedy Matching -->

### 6.3. Dry-run Verification & Edge Cases
<!-- TODO(M03 - Dũng): Chèn bảng trace tay số liệu An–Bình–Chi, biến thể Equal/Chi có ăn và ma trận Edge Cases + kết quả pytest -->

### 6.4. Streamlit Web Application Screenshots

Ứng dụng Web được xây dựng bằng **Python & Streamlit** tại `app.py`, tách biệt hoàn toàn lớp giao diện khỏi lớp logic nghiệp vụ trong `src/` (`models.py`, `validator.py`, `settlement_engine.py`, `workflow_controller.py`, `reporting.py`). Giao diện gồm **4 tab** tương ứng trực tiếp với quy trình 5 bước của bài toán:

1. **Tab 1 — Sổ chứng từ & Nhập liệu:** Hiển thị sổ giao dịch chuẩn hóa, chạy `validate_ledger()` để gắn cảnh báo đỏ nếu có chứng từ `NEEDS_CLARIFICATION`, cho phép bổ sung `proof_ref` và thêm mới `EXPENSE` (nhiều `LineItem`: `INDIVIDUAL`, `SHARED`, `WEIGHTED`) hoặc `REFUND` gắn `parent_tx_id`.
   ![Tab 1 - Sổ chứng từ & Nhập liệu](images/tab1_ledger.png)

2. **Tab 2 — Giải trình phân bổ:** Cho phép chuyển đổi quy tắc giảm giá (`PROPORTIONAL` ↔ `EQUAL`) và xem tức thời bảng giải trình từng người (`gross_share`, `discount_share`, `net_share`), truy vết `LineItems` và số dư ròng dự kiến (`Σ NetBalance = 0 VND ✓`).
   ![Tab 2 - Giải trình phân bổ](images/tab2_allocations.png)

3. **Tab 3 — Cổng đồng thuận & Audit Log:** Hiển thị thanh tiến trình 5 trạng thái (`DRAFT → PENDING_REVIEW → DISPUTED → LOCKED → SETTLED`), phiếu rà soát `Approved` / `Disputed` của từng thành viên, nút mở khóa chỉnh sửa (tăng `version`, reset duyệt, ghi vết) và nhật ký `Audit Log`.
   ![Tab 3 - Cổng đồng thuận & Audit Log](images/tab3_agreement_gate.png)

4. **Tab 4 — Quyết toán & Chuyển khoản:** Chỉ mở khóa khi 100% thành viên đã `APPROVED` và sổ ở trạng thái `LOCKED`; hiển thị bảng số dư ròng cuối cùng, danh sách lệnh chuyển khoản tối ưu (`≤ N - 1` lệnh: `Bình → An: 493,000 VND`, `Bình → Chi: 110,000 VND`), nút xác nhận đã chuyển từng lệnh để chuyển sang `SETTLED`, và nút tải báo cáo `.md`.
   ![Tab 4 - Quyết toán & Chuyển khoản](images/tab4_settlement.png)

#### Hướng dẫn chạy cục bộ & triển khai trực tuyến

```bash
pip install -r requirements.txt
pytest -v
streamlit run app.py
```

* **Triển khai Streamlit Community Cloud:** Kết nối repository `Yuru2812/Topic-9---Group-3`, nhánh `main`, tệp khởi chạy `app.py` (cập nhật URL công khai lên phần đầu `docs/Report.md` sau khi merge toàn bộ các nhánh vào `main`).
