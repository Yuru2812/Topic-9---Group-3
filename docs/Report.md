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

*(Phụ trách: **M05 — Trương Cẩm Tú Nga, MSSV: 25127427** — Đồng bộ trực tiếp với hợp đồng dữ liệu `src/models.py`)*

### 5.1. Lọc bỏ chi tiết thừa vs. Giữ lại thông tin cốt lõi

Trong bài toán quyết toán chi phí chuyến đi chung, dữ liệu gốc nằm rải rác trong lịch sử group chat dưới dạng tin nhắn văn bản, ảnh hóa đơn giấy và ảnh chụp chuyển khoản. Để chuyển đổi dữ liệu phi cấu trúc này thành mô hình tính toán chính xác và kiểm chứng được, nhóm áp dụng phép trừu tượng hóa hai chiều:

| Nhóm thông tin | Các yếu tố cụ thể | Lý do giữ / loại bỏ |
| :--- | :--- | :--- |
| **Chi tiết loại bỏ (`Filtered Out`)** | Tin nhắn tán gẫu, biểu cảm/sticker, thời điểm gửi tin nhắn chi tiết; tên ngân hàng, số tài khoản đầy đủ trên ảnh chụp chuyển khoản; màu sắc, phông chữ, bố cục hóa đơn; tên địa điểm hoặc cảm nhận chủ quan không ảnh hưởng đến phần chia. | Không làm thay đổi dòng tiền thực chi hay nghĩa vụ đóng góp của bất kỳ thành viên nào; giữ lại sẽ gây nhiễu dữ liệu và làm phức tạp hóa quá trình kiểm duyệt. |
| **Thông tin cốt lõi (`Essential Model`)** | Định danh thành viên (`participant_id`), loại dòng tiền (`EXPENSE` / `REFUND`), người trả hộ (`payer_id`), người nhận tiền hoàn (`refund_recipient_id`), mã giao dịch gốc (`parent_tx_id`), số tiền nguyên VND (`gross_amount`, `discount_amount`), quy tắc phân bổ giảm giá (`discount_rule`), chi tiết từng món kèm trọng số (`LineItem.weights_map`), mã đối chiếu chứng từ (`proof_ref`), và trạng thái đồng thuận (`ApprovalState` & `AuditEntry`). | Là tập tối thiểu nhưng đầy đủ để tái tạo phép tính đến từng đồng (`0đ` sai số), xử lý tiền hoàn lệch người chi, tách bạch người trả hộ khỏi người hưởng dịch vụ, và đảm bảo tính minh bạch qua Cổng đồng thuận. |

### 5.2. Mô hình dữ liệu 5 thực thể cốt lõi (`src/models.py`)

Hệ thống đóng băng **05 thực thể cốt lõi** (cùng cấu trúc `Transfer` cho lệnh chuyển khoản đầu ra và container `TripLedger` quản lý toàn bộ sổ cái chuyến đi) trong `src/models.py` để các module `validator.py`, `settlement_engine.py`, `workflow_controller.py`, `reporting.py` và `app.py` dùng chung một hợp đồng dữ liệu:

| STT | Thực thể (`src/models.py`) | Các thuộc tính chính | Thiết kế & Ràng buộc cấu trúc |
| :-: | :--- | :--- | :--- |
| **1** | **`Participant`** | `participant_id`, `name`, `active` (`bool`) | Đại diện cho từng thành viên tham gia chuyến đi (ví dụ: `An`, `Binh`, `Chi`). Ép kiểu boolean nghiêm ngặt cho `active` (chặn lỗi chuỗi `"false"` bị ép thành `True` khi đọc JSON). |
| **2** | **`Transaction`** | `tx_id`, `tx_type` (`TxType`: `EXPENSE`/`REFUND`), `title`, `gross_amount`, `proof_ref`, `status` (`TxStatus`: `VALID`/`NEEDS_CLARIFICATION`), `payer_id`, `refund_recipient_id`, `parent_tx_id`, `discount_amount`, `discount_rule` (`DiscountRule`: `PROPORTIONAL`/`EQUAL`), `line_items`, `notes` | Tách độc lập `payer_id` khỏi danh sách người hưởng và tách riêng `refund_recipient_id` cho khoản `REFUND` (liên kết tới khoản chi gốc qua `parent_tx_id`). Mọi số tiền lưu dạng số nguyên VND không âm; cấm `discount_amount > gross_amount` và cấm `REFUND` có giảm giá. Nếu thiếu `proof_ref` hoặc thiếu trường định danh bắt buộc, `status` tự động chuyển về `NEEDS_CLARIFICATION` để bảo vệ mục tiêu **O1**. |
| **3** | **`LineItem`** | `item_id`, `item_name`, `amount`, `split_type` (`SplitType`: `WEIGHTED`/`SHARED`/`INDIVIDUAL`), `weights_map` (`dict[str, int]`) | Thống nhất cả 3 kiểu chia chi phí trong một cấu trúc trọng số duy nhất: `INDIVIDUAL` (đúng 1 người có trọng số dương), `SHARED` (các trọng số dương bằng nhau), và `WEIGHTED` (trọng số nguyên bất kỳ, ví dụ số đêm ở `2:1:1`). Chặn `amount < 0`, `weights_map` rỗng, trọng số âm hoặc tổng trọng số $\le 0$. |
| **4** | **`Allocation`** *(và `Transfer`)* | `Allocation`: `tx_id`, `participant_id`, `gross_share`, `discount_share`, `net_share`<br/>`Transfer`: `from_participant`, `to_participant`, `amount`, `paid` | `Allocation` lưu kết quả giải trình từng phần chia của mỗi thành viên trên từng giao dịch để hiển thị đối soát trước khi duyệt. `Transfer` biểu diễn từng lệnh chuyển tiền tối ưu sau khi khóa sổ (`amount > 0`, `from_participant != to_participant`). |
| **5** | **`ApprovalState` & `AuditEntry`** | `ApprovalState`: `version`, `workflow_state` (`WorkflowState`), `approvals` (`dict[str, ApprovalDecision]`), `audit_log` (`list[AuditEntry]`)<br/>`AuditEntry`: `timestamp`, `version`, `actor`, `action`, `reason`, `details` | Điều khiển Cổng đồng thuận qua 5 trạng thái (`DRAFT → PENDING_REVIEW → DISPUTED → LOCKED → SETTLED`). `AuditEntry` được khai báo bất biến (`@dataclass(frozen=True)`) nhằm ngăn sửa xóa vết lịch sử kiểm toán sau khi ghi nhận. |

* **Phân định ranh giới trách nhiệm giữa các tầng:**
  * `src/models.py` (M05 — Nga): Đảm bảo tính hợp lệ ở mức **đơn thực thể** (kiểu số nguyên VND, không âm, chuỗi bắt buộc khác rỗng, boolean nghiêm ngặt, `AuditEntry` bất biến, không trùng `participant_id` / `tx_id` trong `TripLedger`, và tự gắn `NEEDS_CLARIFICATION` khi thiếu trường bắt buộc).
  * `src/validator.py` (M04 — Khang): Kiểm tra các quy tắc nghiệp vụ **liên thực thể** (`payer_id`, `refund_recipient_id`, các khóa trong `weights_map` phải tồn tại trong danh sách thành viên; `parent_tx_id` của `REFUND` phải trỏ tới `EXPENSE` hợp lệ; tổng `line_items.amount` phải khớp `gross_amount`; tổng hoàn tiền không vượt chi phí gốc).
  * `src/workflow_controller.py` (M01 — Bình): Thực thi chuyển trạng thái State Machine, tăng `version`, gọi `reset_approvals()` và ghi `AuditEntry` mỗi khi chỉnh sửa dữ liệu sau khi đã gửi duyệt.

### 5.3. Ví dụ trừu tượng hóa dữ liệu Chủ đề 9 (JSON)

Đoạn JSON dưới đây biểu diễn trọn vẹn các giao dịch của tình huống Chủ đề 9 theo đúng định dạng nạp trực tiếp vào `TripLedger.from_dict()` / `load_ledger_from_json()`:

> **Lưu ý về dữ liệu minh họa cho bữa tối (`TX03`):** Đề bài gốc (`Topic.pdf`) nêu rõ *Chi trả hộ bữa tối cho 2 thực khách gồm món riêng, món chung và giảm giá `40,000đ`*, nhưng không quy định tên 2 thực khách cũng như giá chi tiết từng món. Do đó, nhóm thống nhất sử dụng bộ số liệu giả định chuẩn hóa cho kịch bản Dry-run mặc định gồm **An và Bình** là 2 thực khách (`180,000đ`, `120,000đ`, `100,000đ` — tổng `400,000đ`, giảm `40,000đ`, thực trả `360,000đ`) để minh họa rõ cơ chế tách `payer_id` khỏi `weights_map`. Hệ thống vẫn hỗ trợ trường hợp Chi là 1 trong 2 thực khách hoặc chuyển quy tắc giảm giá sang `EQUAL` mà không thay đổi mô hình dữ liệu.

```json
{
  "trip_name": "Topic 9 - Shared Trip (An, Binh, Chi)",
  "currency": "VND",
  "participants": [
    {"participant_id": "An", "name": "An", "active": true},
    {"participant_id": "Binh", "name": "Bình", "active": true},
    {"participant_id": "Chi", "name": "Chi", "active": true}
  ],
  "transactions": [
    {
      "tx_id": "TX01",
      "tx_type": "EXPENSE",
      "title": "Accommodation (4 nights total)",
      "gross_amount": 1200000,
      "proof_ref": "receipt_hotel_01.jpg",
      "status": "VALID",
      "payer_id": "An",
      "refund_recipient_id": null,
      "parent_tx_id": null,
      "discount_amount": 0,
      "discount_rule": "PROPORTIONAL",
      "line_items": [
        {
          "item_id": "LI01",
          "item_name": "Room charge by nights (2:1:1)",
          "amount": 1200000,
          "split_type": "WEIGHTED",
          "weights_map": {"An": 2, "Binh": 1, "Chi": 1}
        }
      ],
      "notes": "An stayed 2 nights; Binh and Chi stayed 1 night each."
    },
    {
      "tx_id": "TX02",
      "tx_type": "REFUND",
      "title": "Accommodation refund received by Binh",
      "gross_amount": 200000,
      "proof_ref": "bank_refund_02.png",
      "status": "VALID",
      "payer_id": null,
      "refund_recipient_id": "Binh",
      "parent_tx_id": "TX01",
      "discount_amount": 0,
      "discount_rule": "PROPORTIONAL",
      "line_items": [],
      "notes": "Refund transferred to Binh's account instead of An."
    },
    {
      "tx_id": "TX03",
      "tx_type": "EXPENSE",
      "title": "Dinner paid by Chi on behalf of 2 diners (Illustrative Dry-run)",
      "gross_amount": 400000,
      "proof_ref": "dinner_bill_03.jpg",
      "status": "VALID",
      "payer_id": "Chi",
      "refund_recipient_id": null,
      "parent_tx_id": null,
      "discount_amount": 40000,
      "discount_rule": "PROPORTIONAL",
      "line_items": [
        {
          "item_id": "LI02",
          "item_name": "An individual dish",
          "amount": 180000,
          "split_type": "INDIVIDUAL",
          "weights_map": {"An": 1}
        },
        {
          "item_id": "LI03",
          "item_name": "Binh individual dish",
          "amount": 120000,
          "split_type": "INDIVIDUAL",
          "weights_map": {"Binh": 1}
        },
        {
          "item_id": "LI04",
          "item_name": "Shared dishes (An & Binh)",
          "amount": 100000,
          "split_type": "SHARED",
          "weights_map": {"An": 1, "Binh": 1}
        }
      ],
      "notes": "Assumed illustrative breakdown (180k/120k/100k) for An & Binh; discount 40k from prompt."
    }
  ],
  "transfers": [],
  "approval_state": {
    "version": 1,
    "workflow_state": "DRAFT",
    "approvals": {
      "An": "PENDING",
      "Binh": "PENDING",
      "Chi": "PENDING"
    },
    "audit_log": []
  }
}
```

### 5.4. Công thức toán học & Bất biến bảo toàn tiền tệ

Toàn bộ phép tính được thực hiện trên miền **số nguyên VND ($\mathbb{Z}$)** nhằm triệt tiêu sai số dấu phẩy động:

1. **Phân bổ một dòng món (`LineItem`) theo trọng số $w_p \ge 0$:**
   Với tổng trọng số $W = \sum_{k} w_k > 0$, phần phân bổ lý thuyết của thành viên $p$ cho số tiền $A$ là:
   $$\text{Share}_p = A \times \frac{w_p}{W}$$
   Phần lẻ sau khi lấy phần nguyên $\lfloor \text{Share}_p \rfloor$ được phân phối bằng thuật toán **Largest Remainder** để đảm bảo $\sum_{p} \text{Share}_p^{\text{int}} = A$ tuyệt đối.

2. **Phần chịu ròng trên một giao dịch (`Allocation`):**
   $$\text{net\_share}_{t,p} = \text{gross\_share}_{t,p} - \text{discount\_share}_{t,p}$$
   trong đó $\text{discount\_share}_{t,p}$ được phân bổ theo `PROPORTIONAL` (tỷ lệ với $\text{gross\_share}_{t,p}$) hoặc `EQUAL` (chia đều cho các thành viên có $\text{gross\_share}_{t,p} > 0$), và tổng chi phí ròng của giao dịch đã trừ các khoản `REFUND` có `parent_tx_id == t`.

3. **Số dư ròng cá nhân (`NetBalance`):**
   Với mỗi thành viên $p \in P$:
   $$\text{NetBalance}[p] = \text{TotalPaid}[p] - \text{TotalRefundReceived}[p] - \text{TotalFairShare}[p]$$
   * $\text{NetBalance}[p] > 0$: thành viên $p$ là chủ nợ (**được nhận lại** tiền).
   * $\text{NetBalance}[p] < 0$: thành viên $p$ là con nợ (**phải trả thêm** tiền).
   * $\text{NetBalance}[p] = 0$: thành viên $p$ **đã cân bằng**, không tham gia lệnh chuyển khoản.

4. **Bất biến kiểm chứng bảo toàn tiền tệ (Conservation of Money Invariant):**
   $$\sum_{p \in P} \text{NetBalance}[p] = 0$$
   Bất biến này bắt buộc thỏa mãn trước khi hệ thống cho phép chuyển sang trạng thái `PENDING_REVIEW` và trước khi xuất danh sách $\le N - 1$ lệnh chuyển khoản tối ưu ở bước `LOCKED`.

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