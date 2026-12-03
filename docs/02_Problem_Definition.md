## 2. Problem Definition

### 2.1. Bối cảnh bài toán & Khoảng cách trạng thái (Current State vs Desired State)

Trong một chuyến đi chung, các thành viên thường gửi ảnh hóa đơn và ảnh chụp màn hình chuyển khoản rải rác trong nhóm chat. Sau chuyến đi, người giữ sổ phải tự tổng hợp chứng từ, dò xem ai tham gia khoản nào và tính số tiền mỗi người phải trả hoặc được nhận lại. Trong kịch bản Chủ đề 9, bài toán xuất hiện đồng thời nhiều tình huống thực tế dễ gây nhầm lẫn:
* **Tiền phòng:** An đã trả `1,200,000đ`, nhưng khoản hoàn `200,000đ` lại chuyển vào tài khoản của **Bình**; đồng thời An ở `2` đêm, còn Bình và Chi mỗi người ở `1` đêm.
* **Bữa tối:** Chi trả hộ hóa đơn bữa tối cho `2` thực khách, trong đó có **món riêng**, **món chung**, và khoản **giảm giá `40,000đ`**.

| Trạng thái hiện tại (Current State) | Trạng thái kỳ vọng (Desired State) |
| :--- | :--- |
| • Chứng từ và tin nhắn giải thích nằm rời rạc trên group chat, dễ sót hoặc thiếu người hưởng.<br/>• Tính nhẩm thủ công dễ nhầm lẫn giữa **người chi hộ**, **người nhận tiền hoàn** và **người sử dụng dịch vụ**.<br/>• Không có bước rà soát có cấu trúc trước khi chốt sổ, dẫn đến tranh cãi hoặc phải tính lại nhiều lần. | • Mọi chứng từ được chuẩn hóa vào một sổ cái thống nhất, gắn `proof_ref` và chặn các mục thiếu thông tin (`NEEDS_CLARIFICATION`).<br/>• Chi phí chia đúng theo trọng số/món ăn, hạch toán chuẩn khoản hoàn chéo người và phân bổ giảm giá minh bạch (`0đ` sai số).<br/>• Có **Cổng đồng thuận (Agreement Gate)** để cả nhóm duyệt trước khi khóa sổ và xuất tối đa `N - 1` lệnh chuyển khoản tối ưu. |

---

### 2.2. Bốn yếu tố cốt lõi của Problem Definition (W01–W02)

#### 1. Identify Stakeholders (Các bên liên quan)
* **Người giữ sổ (Record-keeper):** Người thu thập hóa đơn/ảnh chuyển khoản từ group chat, nhập liệu chuẩn hóa, xử lý thắc mắc và phát hành bảng quyết toán cuối cùng.
* **Thành viên chuyến đi (Trip Participants — An, Bình, Chi):** Người trực tiếp rà soát phần chia của bản thân, gửi khiếu nại nếu phát hiện sai sót và bấm xác nhận đồng thuận trước khi chốt sổ.
* **Người chi hộ (Payers):** Thành viên ứng tiền thanh toán cho nhà cung cấp (ví dụ: An trả tiền phòng `1,200,000đ`; Chi trả hộ bữa tối).
* **Người nhận tiền hoàn (Refund Recipients):** Thành viên thực tế nhận tiền hoàn lại từ nhà cung cấp, có thể khác với người đã chi ban đầu (ví dụ: Bình nhận `200,000đ` tiền hoàn phòng).
* **Giảng viên & Trợ giảng (Evaluators):** Bên đánh giá mức độ chặt chẽ của phân tích Tư duy tính toán, tính đầy đủ của workflow và độ chính xác của ứng dụng demo.

#### 2. Clarify Objectives (Mục tiêu cụ thể, đo lường & kiểm chứng được)

| Mã | Mục tiêu | Tiêu chí đo lường cụ thể (Measurable Criteria) | Cách thức kiểm chứng |
| :-: | :--- | :--- | :--- |
| **O1** | **Chuẩn hóa chứng từ đầu vào** | 100% giao dịch trước khi đưa vào quyết toán phải có mã chứng từ (`proof_ref`), người chi/người nhận hoàn hợp lệ và trạng thái `VALID`. | Kiểm tra bằng `validator.py` với ca thiếu chứng từ (`NEEDS_CLARIFICATION`). |
| **O2** | **Phân bổ chi phí chính xác (`0đ` sai số)** | Hỗ trợ chia theo trọng số (`2:1:1`), theo từng dòng món (`INDIVIDUAL` / `SHARED`), và phân bổ giảm giá (`PROPORTIONAL` mặc định / `EQUAL`) kèm làm tròn `Largest Remainder` không lệch tổng hóa đơn. | Đối chiếu kết quả `settlement_engine.py` với Dry-run tính tay An–Bình–Chi. |
| **O3** | **Hạch toán đúng Refund lệch người chi** | Tách độc lập `TotalPaid` và `TotalRefundReceived` theo từng người; khoản hoàn làm giảm chi phí ròng của giao dịch gốc nhưng cộng vào nợ phải trả lại của đúng người nhận hoàn. | Kiểm thử trực tiếp với cặp `TX01` (`1,200,000đ`) và `TX02` (hoàn `200,000đ` cho Bình). |
| **O4** | **Đảm bảo đồng thuận nhóm & truy vết** | Chỉ cho phép khóa sổ (`LOCKED`) khi 100% thành viên hoạt động bấm `APPROVED` trên cùng một phiên bản dữ liệu; mọi sửa đổi sau khi gửi duyệt phải tăng `version`, lưu `Audit Log` và đặt lại phiếu duyệt về `PENDING`. | Kiểm thử tự động chuyển trạng thái qua bộ unit tests của `WorkflowController`. |
| **O5** | **Tối ưu hóa giao dịch thanh toán** | Tổng hợp số dư ròng thỏa mãn bất biến $\sum_p \text{NetBalance}[p] = 0$ và tạo danh sách lệnh chuyển khoản gồm tối đa `N - 1` giao dịch. | Kiểm tra bất biến tổng `0` và đếm số lệnh đầu ra của `simplify_debts()`. |
| **O6** | **Kiểm thử tự động & Kiểm chứng biên** | Đạt `100%` pass trên toàn bộ bộ kiểm thử `pytest` cho ca chuẩn Chủ đề 9, biến thể `EQUAL`, làm tròn tiền lẻ, refund chéo người và trạng thái tranh chấp. | Chạy `pytest -v` và đối soát với kết quả Dry-run tính tay. |

#### 3. Define Inputs and Expected Outputs (Đầu vào & Đầu ra kỳ vọng)

| Đầu vào (Inputs) | Đầu ra kỳ vọng (Expected Outputs) |
| :--- | :--- |
| • **Danh sách thành viên:** `participant_id`, `name`, trạng thái hoạt động (`active`).<br/>• **Chứng từ từ group chat:** Ảnh hóa đơn, ảnh chụp chuyển khoản (`proof_ref`), ghi chú văn bản.<br/>• **Thông tin giao dịch:** Loại (`EXPENSE` / `REFUND`), người trả (`payer_id`), người nhận hoàn (`refund_recipient_id`), giao dịch gốc (`parent_tx_id`), tổng tiền trước giảm (`gross_amount`), mức giảm giá (`discount_amount`), quy tắc giảm giá (`PROPORTIONAL` / `EQUAL`).<br/>• **Chi tiết phân bổ (`LineItems`):** Tên món, số tiền từng món, kiểu chia (`WEIGHTED` / `SHARED` / `INDIVIDUAL`) và trọng số (`weights_map`).<br/>• **Phản hồi rà soát:** Quyết định `APPROVED` hoặc `DISPUTED` kèm lý do của từng thành viên. | • **Sổ chứng từ đã thẩm định:** Phân biệt rõ các khoản `VALID` và các khoản `NEEDS_CLARIFICATION` cần hỏi lại.<br/>• **Bảng giải trình cá nhân (Transparency Breakdown):** Số tiền trước giảm (`gross_share`), phần giảm được hưởng (`discount_share`), và phần phải chịu ròng (`net_share`) của từng người trên từng giao dịch.<br/>• **Bảng tổng hợp số dư ròng:** `TotalPaid`, `TotalRefundReceived`, `TotalFairShare`, và `NetBalance` của mỗi thành viên.<br/>• **Nhật ký kiểm toán & Trạng thái đồng thuận:** Phiên bản (`version`), trạng thái (`DRAFT` / `PENDING_REVIEW` / `DISPUTED` / `LOCKED` / `SETTLED`), và danh sách `AuditEntry`.<br/>• **Kế hoạch chuyển khoản tối ưu:** Danh sách lệnh `From -> To : Amount` (`≤ N - 1` lệnh) kèm trạng thái đã thanh toán. |

#### 4. State Constraints (Các ràng buộc & Giới hạn)
* **Ràng buộc toán học & tiền tệ:** Mọi khoản tiền tính bằng số nguyên **VND** (`int`); tổng các phần chia của từng hóa đơn phải khớp tuyệt đối số tiền thực trả sau giảm giá; tổng toàn bộ `NetBalance` luôn phải bằng `0`.
* **Ràng buộc cổng đồng thuận (Agreement Gate):**
  * Cấm chuyển từ `DRAFT` sang `PENDING_REVIEW` nếu còn bất kỳ giao dịch nào có `status == NEEDS_CLARIFICATION`, thiếu `proof_ref`, có lỗi kiểm tra đầu vào, hoặc vi phạm bất biến tổng bằng `0`.
  * Cấm chuyển sang `LOCKED` nếu chưa đủ `100%` thành viên `APPROVED`.
  * Khi một bản ghi bị khiếu nại (`DISPUTED`) hoặc cần chỉnh sửa lại từ `PENDING_REVIEW`, hệ thống bắt buộc tăng `version`, ghi `AuditEntry` và **reset toàn bộ phiếu duyệt của mọi thành viên về `PENDING`**.
  * Khi đã đạt `LOCKED` hoặc `SETTLED`, dữ liệu giao dịch trở nên bất biến (immutable), không cho phép sửa đổi hoặc mở lại.
* **Ràng buộc phạm vi & công nghệ:** Ứng dụng chạy bằng Python + Streamlit + dữ liệu JSON có cấu trúc; không tự động OCR ảnh hóa đơn hay kết nối API ngân hàng thật (chứng từ ảnh được tham chiếu qua `proof_ref` để thành viên tự đối chiếu).

---

### 2.3. Problem Analysis Framework & Pólya's Framework

* **What do we know?** Nhóm có 3 thành viên (`An`, `Bình`, `Chi`); An trả phòng `1,200,000đ` nhưng Bình nhận hoàn `200,000đ`; số đêm ở theo tỷ lệ `2:1:1`; Chi trả hộ bữa tối cho 2 thực khách gồm món riêng, món chung và giảm giá `40,000đ`.
* **What do we want?** Một workflow rõ ràng giúp người giữ sổ chuẩn hóa dữ liệu chat, tính phần chia công bằng, để cả nhóm đồng ý phần chia rồi mới chốt ai trả ai bao nhiêu.
* **What are the rules or constraints?** Tiền hoàn ghi nhận cho đúng người nhận (`Bình`) đồng thời giảm chi phí chung của phòng; món riêng tính cho đúng người ăn; không chốt nợ khi còn thành viên chưa đồng ý.
* **What's missing (Các điểm chưa tường minh trong đề & cách giải quyết)?** Đề bài chưa nêu đích danh 2 thực khách bữa tối là ai (Chi có ăn hay chỉ trả hộ 2 người khác) và chưa chốt quy tắc chia khoản giảm giá `40,000đ`. Hệ thống giải quyết bằng cách **tham số hóa** hoàn toàn: tách `payer_id` khỏi `LineItem.weights_map` (mặc định Dry-run: Chi trả hộ cho An và Bình, nếu Chi là một trong hai thực khách chỉ cần thay đổi `weights_map`) và mặc định chia giảm giá theo tỷ lệ `PROPORTIONAL` (cho phép chuyển sang `EQUAL` khi nhóm thống nhất).
* **Pólya's Criterion ("Làm sao biết bài toán đã được giải xong?"):** Khi 100% chứng từ đạt `VALID`, $\sum \text{NetBalance}[p] = 0$, 100% thành viên đã bấm `APPROVED` trên phiên bản dữ liệu mới nhất, và bảng chuyển khoản tối ưu (`≤ N - 1` lệnh) đã được khóa sổ.

---

### 2.4. Yêu cầu chức năng & Phi chức năng (Functional & Non-Functional Requirements)

* **Functional Requirements (FR):**
  * `FR1`: Lưu và kiểm tra tính đầy đủ chứng từ đầu vào (`proof_ref`, `payer_id`, `refund_recipient_id`, tổng `line_items`).
  * `FR2`: Hỗ trợ đồng thời giao dịch `EXPENSE` và `REFUND` liên kết qua `parent_tx_id`.
  * `FR3`: Hỗ trợ 3 kiểu chia ở cấp `LineItem`: `WEIGHTED`, `SHARED`, `INDIVIDUAL`.
  * `FR4`: Hỗ trợ phân bổ giảm giá cấp hóa đơn theo `PROPORTIONAL` và `EQUAL`, bảo toàn tổng bằng `Largest Remainder`.
  * `FR5`: Vận hành máy trạng thái Cổng đồng thuận (`DRAFT → PENDING_REVIEW ↔ DISPUTED → LOCKED → SETTLED`) kèm `Audit Log`.
  * `FR6`: Tính `NetBalance` và tối ưu danh sách lệnh chuyển khoản (`Greedy Matching`).
* **Non-Functional Requirements (NFR):**
  * `NFR1` (**Độ chính xác**): Tính toán số nguyên VND, sai số làm tròn `0đ`.
  * `NFR2` (**Tính minh bạch & truy vết**): Mọi thay đổi và khiếu nại đều lưu vết kèm `version`, `actor`, `reason`, `timestamp`.
  * `NFR3` (**Khả năng cộng tác từ xa**): Giao diện Web Streamlit triển khai online giúp cả nhóm kiểm tra và xác nhận đồng thuận mọi lúc.
  * `NFR4` (**Khả năng kiểm thử**): Tách rời hoàn toàn logic tính toán/workflow (`src/`) khỏi giao diện (`app.py`) để kiểm thử tự động bằng `pytest`.

#### Sơ đồ máy trạng thái Cổng đồng thuận (Agreement Gate State Machine)

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> PENDING_REVIEW: "100% chứng từ VALID & Sum(NetBalance) == 0"
    PENDING_REVIEW --> DISPUTED: "Có >= 1 thành viên khiếu nại kèm lý do"
    DISPUTED --> DRAFT: "Mở khóa sửa, tăng version & reset toàn bộ APPROVALS"
    PENDING_REVIEW --> DRAFT: "Chủ sổ chủ động sửa, tăng version & reset APPROVALS"
    PENDING_REVIEW --> LOCKED: "100% thành viên active bấm APPROVED"
    LOCKED --> SETTLED: "Tất cả lệnh chuyển khoản đã xác nhận thanh toán"
    SETTLED --> [*]
```
