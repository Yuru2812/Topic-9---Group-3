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

### 5.1. Lọc Bỏ Chi Tiết Thừa vs. Giữ Lại Thông Tin Cốt Lõi

Để chuyển đổi các tin nhắn và ảnh chứng từ rời rạc trong group chat thành một bài toán tính toán rõ ràng, nhóm thực hiện bước trừu tượng hóa bằng cách tách bạch thông tin nhiễu khỏi các yếu tố trực tiếp quyết định phần chia và quy trình đồng thuận:

| Nhóm thông tin | Chi tiết cụ thể | Lý do xử lý |
| :--- | :--- | :--- |
| **Loại bỏ (Filtered Out)** | Nội dung tán gẫu, cảm xúc, sticker, giờ gửi tin nhắn chi tiết; tên ngân hàng hoặc số tài khoản đầy đủ trên ảnh chụp chuyển khoản; màu sắc, định dạng hóa đơn giấy; tên quán ăn không ảnh hưởng phép chia. | Không làm thay đổi dòng tiền, tỷ lệ phân bổ hay kết quả quyết toán cuối cùng; giữ lại chỉ làm rối mô hình dữ liệu. |
| **Giữ lại (Essential Model)** | Danh tính thành viên (`participant_id`, `name`, `active`); dòng tiền (`tx_type`, `payer_id`, `refund_recipient_id`, `parent_tx_id`, `gross_amount`, `discount_amount`); chi tiết món/trọng số (`line_items`, `split_type`, `weights_map`); quy tắc giảm giá (`discount_rule`); mã chứng từ đối chiếu (`proof_ref`, `status`); trạng thái đồng thuận & kiểm toán (`ApprovalState`, `AuditEntry`). | Là tập dữ liệu tối thiểu nhưng đủ để tính chính xác đến từng đồng (`0đ` sai số), truy vết minh bạch về từng món/chứng từ và kiểm soát Cổng đồng thuận. |

### 5.2. Mô Hình Dữ Liệu 5 Thực Thể Cốt Lõi (Frozen Data Contract — `src/models.py`)

Hệ thống chuẩn hóa toàn bộ dữ liệu vào container gốc **`TripLedger`** (`trip_name`, `currency`, `participants`, `transactions`, `transfers`, `approval_state`) gồm 5 thực thể cốt lõi đã đóng băng làm hợp đồng chung cho toàn nhóm:

| STT | Thực thể (`Class`) | Các trường dữ liệu cốt lõi | Vai trò & Ràng buộc dữ liệu |
| :-: | :--- | :--- | :--- |
| **1** | **`Participant`** | `participant_id`, `name`, `active` | Đại diện thành viên chuyến đi. `active` bắt buộc kiểu `bool` nghiêm ngặt (chặn chuỗi `"false"` bị ép thành `True`). Không cho phép trùng `participant_id` sau khi chuẩn hóa khoảng trắng trong `TripLedger`. |
| **2** | **`Transaction`** | `tx_id`, `tx_type` (`EXPENSE` / `REFUND`), `title`, `gross_amount`, `proof_ref`, `status` (`VALID` / `NEEDS_CLARIFICATION`), `payer_id`, `refund_recipient_id`, `parent_tx_id`, `discount_amount`, `discount_rule` (`PROPORTIONAL` / `EQUAL`), `line_items`, `notes` | Tách độc lập `payer_id` và `refund_recipient_id` để xử lý tiền hoàn chéo người và người trả hộ không trực tiếp ăn. Toàn bộ số tiền lưu kiểu số nguyên **VND** (`int >= 0`). `title` bắt buộc khác rỗng; `discount_amount <= gross_amount` và `REFUND` không có giảm giá. Nếu thiếu `proof_ref`, `payer_id` (với `EXPENSE`) hoặc thiếu `refund_recipient_id`/`parent_tx_id` (với `REFUND`), trạng thái tự động hạ về `NEEDS_CLARIFICATION` (bảo vệ mục tiêu **O1**). |
| **3** | **`LineItem`** | `item_id`, `item_name`, `amount`, `split_type` (`WEIGHTED` / `SHARED` / `INDIVIDUAL`), `weights_map` (`dict[participant_id, int]`) | Biểu diễn từng khoản/món có thể chia riêng. Chặn `amount < 0`, `weights_map` rỗng, trọng số âm và `total_weight <= 0`. **Phát hiện trùng ID sau khi bỏ khoảng trắng** (ví dụ `"An": 2` và `" An ": 1`) và báo lỗi yêu cầu xác nhận trọng số thay vì âm thầm ghi đè. Kiểm tra khớp `split_type`: `INDIVIDUAL` đúng 1 người có trọng số dương; `SHARED` các trọng số dương phải bằng nhau. |
| **4** | **`Allocation`** & **`Transfer`** | `Allocation(tx_id, participant_id, gross_share, discount_share, net_share)`; `Transfer(from_participant, to_participant, amount, paid)` | `Allocation` là căn cứ giải trình minh bạch cho từng thành viên trên từng hóa đơn. `Transfer` biểu diễn lệnh chuyển khoản tối ưu (`amount > 0`, `from_participant != to_participant`). Theo quy tắc **Agreement Gate**, lệnh `Transfer` chỉ được hiển thị và xuất báo cáo khi `workflow_state` đạt `LOCKED` hoặc `SETTLED`; trước đó hệ thống chỉ hiển thị bảng phần chia để nhóm rà soát và duyệt. |
| **5** | **`ApprovalState`** & **`AuditEntry`** | `ApprovalState(version, workflow_state, approvals, audit_log)`; `AuditEntry(timestamp, version, actor, action, reason, details)` | Quản lý trạng thái Cổng đồng thuận (`DRAFT → PENDING_REVIEW → DISPUTED → LOCKED → SETTLED`), phiếu duyệt của từng thành viên (`PENDING` / `APPROVED` / `DISPUTED`) và `version > 0`. `AuditEntry` được khai báo `@dataclass(frozen=True)` để đảm bảo tính bất biến của nhật ký kiểm toán. |

> **Phân định ranh giới kiểm tra giữa `src/models.py` và `src/validator.py`:** `src/models.py` chịu trách nhiệm các ràng buộc cấu trúc đơn thực thể (kiểu dữ liệu, tiền nguyên VND không âm, phát hiện trùng ID sau khi bỏ khoảng trắng, bất biến `AuditEntry`, cờ `NEEDS_CLARIFICATION` khi thiếu trường bắt buộc). Các quy tắc nghiệp vụ liên thực thể (kiểm tra `payer_id`, `refund_recipient_id`, khóa của `weights_map` tồn tại trong `participants`; `parent_tx_id` trỏ đúng giao dịch `EXPENSE` hợp lệ; `sum(line_items.amount) == gross_amount`; tổng refund không vượt quá chi phí ròng) được tách riêng sang `src/validator.py` (M04 — Khang).

### 5.3. Ví Dụ Trừu Tượng Hóa (JSON Chuẩn Hóa Cho Chủ Đề 9)

> **Lưu ý về dữ liệu minh họa:** Đề bài gốc (`Topic.pdf`) cho biết An trả `1,200,000đ` tiền phòng (ở `2` đêm), Bình nhận hoàn `200,000đ` (ở `1` đêm), Chi ở `1` đêm và Chi trả hộ bữa tối cho `2` thực khách gồm món riêng, món chung cùng giảm giá `40,000đ`, nhưng **không nêu giá cụ thể từng món hay danh tính 2 thực khách**. Do đó, trong cấu trúc JSON dưới đây, nhóm sử dụng bộ số liệu **giả định chuẩn hóa để minh họa Dry-run** (2 thực khách là **An** và **Bình**; món riêng An `180,000đ`, món riêng Bình `120,000đ`, món chung `100,000đ`). Mô hình vẫn xử lý nguyên vẹn trường hợp Chi là 1 trong 2 thực khách hoặc đổi quy tắc giảm giá sang `EQUAL` chỉ bằng việc cập nhật `weights_map` / `discount_rule`.

```json
{
  "trip_name": "Shared Trip - Topic 9",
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
      "discount_amount": 0,
      "discount_rule": "PROPORTIONAL",
      "line_items": [
        {
          "item_id": "LI01",
          "item_name": "Room charge by nights",
          "amount": 1200000,
          "split_type": "WEIGHTED",
          "weights_map": {"An": 2, "Binh": 1, "Chi": 1}
        }
      ]
    },
    {
      "tx_id": "TX02",
      "tx_type": "REFUND",
      "title": "Accommodation refund sent to Binh",
      "gross_amount": 200000,
      "proof_ref": "bank_refund_02.png",
      "status": "VALID",
      "refund_recipient_id": "Binh",
      "parent_tx_id": "TX01"
    },
    {
      "tx_id": "TX03",
      "tx_type": "EXPENSE",
      "title": "Dinner paid by Chi on behalf of 2 diners (demo breakdown)",
      "gross_amount": 400000,
      "proof_ref": "dinner_bill_03.jpg",
      "status": "VALID",
      "payer_id": "Chi",
      "discount_amount": 40000,
      "discount_rule": "PROPORTIONAL",
      "line_items": [
        {"item_id": "LI02", "item_name": "An individual dish", "amount": 180000, "split_type": "INDIVIDUAL", "weights_map": {"An": 1}},
        {"item_id": "LI03", "item_name": "Binh individual dish", "amount": 120000, "split_type": "INDIVIDUAL", "weights_map": {"Binh": 1}},
        {"item_id": "LI04", "item_name": "Shared dishes", "amount": 100000, "split_type": "SHARED", "weights_map": {"An": 1, "Binh": 1}}
      ]
    }
  ],
  "transfers": [],
  "approval_state": {
    "version": 1,
    "workflow_state": "DRAFT",
    "approvals": {"An": "PENDING", "Binh": "PENDING", "Chi": "PENDING"},
    "audit_log": []
  }
}
```

### 5.4. Công Thức Toán Học & Bất Biến Bảo Toàn Tiền Tệ

Với mỗi thành viên $p$ trong tập thành viên hoạt động $P$:

$$\text{NetBalance}[p] = \text{TotalPaid}[p] - \text{TotalRefundReceived}[p] - \text{TotalFairShare}[p]$$

Trong đó:
* $\text{TotalPaid}[p]$: tổng số tiền thực chi (`gross_amount - discount_amount`) của các giao dịch `EXPENSE` hợp lệ mà $p$ là `payer_id` (tách biệt với việc $p$ có sử dụng dịch vụ hay không).
* $\text{TotalRefundReceived}[p]$: tổng số tiền các giao dịch `REFUND` hợp lệ mà $p$ là `refund_recipient_id`.
* $\text{TotalFairShare}[p] = \sum_{tx} \text{net\_share}(tx, p)$: tổng phần chi phí ròng thực tế mà $p$ phải chịu sau khi trừ phần hoàn trên giao dịch gốc và phân bổ giảm giá bằng thuật toán làm tròn **Largest Remainder**.

**Ý nghĩa dấu & Bất biến kiểm chứng (Invariant):**
* $\text{NetBalance}[p] > 0$: thành viên $p$ **được nhận lại** tiền (Chủ nợ — Creditor).
* $\text{NetBalance}[p] < 0$: thành viên $p$ **phải trả thêm** tiền (Con nợ — Debtor).
* $\text{NetBalance}[p] = 0$: thành viên $p$ đã cân bằng, không cần chuyển hay nhận tiền.
* **Bất biến bảo toàn tiền tệ:** Với mọi sổ cái hợp lệ được phân bổ bằng số nguyên VND và Largest Remainder, tổng số dư ròng toàn nhóm luôn thỏa mãn:

$$\sum_{p \in P} \text{NetBalance}[p] = 0$$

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