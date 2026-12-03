# Kế Hoạch Triển Khai & Bóc Tách Chủ Đề 9 — Nhóm 3

> **Môn học:** CSC10014 – Tư duy tính toán (Computational Thinking)  
> **Chủ đề:** 9. Settling Shared Trip Expenses (Quyết toán chi phí chuyến đi chung)  
> **Nhóm thực hiện:** Nhóm 3 (06 thành viên) — Làm việc từ xa qua **GitHub**  
> **Sản phẩm bàn giao:** `Report.pdf` (đúng 06 mục chuẩn) + **Web App Python & Streamlit** (lõi `src/` tách biệt, kiểm thử tự động `pytest`, deploy trên Streamlit Community Cloud)

---

## 1. Tổng Quan Dự Án & Các Nút Thắt Nghiệp Vụ Đã Chốt

### 1.1. Tóm tắt 5 "điểm gài" của Chủ đề 9

1. **Chứng từ rời rạc trong group chat:** Thành viên gửi ảnh hóa đơn và ảnh chụp chuyển khoản rải rác, dễ thiếu thông tin người hưởng hoặc hóa đơn gốc → bắt buộc chuẩn hóa thành sổ cái có gắn `proof_id` và trạng thái kiểm tra đầu vào (`Needs_Clarification`).
2. **Tiền hoàn (Refund) lệch người chi:** An trả `1,200,000đ` tiền phòng, nhưng khoản hoàn `200,000đ` lại chuyển vào tài khoản **Bình** → phải tách bạch **Chi phí ròng (`1,000,000đ`)** khỏi **Dòng tiền cá nhân** (`Paid` của An `+1,200,000đ`, `RefundReceived` của Bình `200,000đ`).
3. **Chia theo trọng số không đều:** An ở `2` đêm, Bình và Chi mỗi người `1` đêm → chia theo tỷ lệ `2 : 1 : 1` (`500,000đ / 250,000đ / 250,000đ`), không chia đều `1/3`.
4. **Người trả hộ khác thực khách & hóa đơn hỗn hợp có giảm giá:** Chi trả hộ hóa đơn bữa tối cho `2` thực khách, gồm **món riêng**, **món chung**, và **giảm giá `40,000đ`**.
5. **Cổng đồng thuận (Agreement Gate) trước khi quyết toán:** Người giữ sổ muốn cả nhóm thống nhất phần chia của từng người trước khi xác định ai nợ ai hoặc nhận lại bao nhiêu với số lượt chuyển khoản tối thiểu.

### 1.2. Hai quy tắc thiết kế đã thống nhất

* **Tách độc lập `payer_id` và `beneficiaries`:** Không mặc định người trả tiền phải là người ăn/sử dụng dịch vụ. Trong bản **Dry-run mặc định**, giả định Chi trả hộ bữa tối cho **An và Bình**; đồng thời hệ thống hỗ trợ nguyên vẹn trường hợp Chi là 1 trong 2 thực khách chỉ bằng việc đổi danh sách `beneficiaries` trên cùng một công thức.
* **Quy tắc phân bổ giảm giá `40,000đ`:** Mặc định chia **theo tỷ lệ tổng tiền món trước giảm giá (`Proportional`)** kèm xử lý tiền lẻ bằng thuật toán **Largest Remainder** để tổng các phần chia luôn khớp tuyệt đối `0đ` sai số. Hệ thống cho phép nhóm chuyển sang **chia đều (`Equal`)** ở bước thống nhất nếu tất cả đồng ý.

---

## 2. Cấu Trúc `Report.pdf` & Bóc Tách Chuẩn Theo 4 Module CT

Toàn bộ nội dung chuyên môn dưới đây được bóc tách khớp 1–1 với **06 mục bắt buộc của `Report.pdf`** và **04 module môn học** (*Problem Analysis* → *Decomposition* → *Pattern Recognition* → *Abstraction* → *Demo Application*).

---

### Mục 1 (`Report.pdf`): `Group Member, Contribution`

| STT | MSSV | Họ và tên | Vai trò chính | Mục phụ trách trong `Report.pdf` & Web App | Đóng góp |
| :-: | :--- | :--- | :--- | :--- | :-: |
| 1 | `25127020` | **Nguyễn Phi Bảo Bình** | Trưởng nhóm · Kiến trúc Workflow & Điều phối GitHub | Mục 1 (Logbook đóng góp), Mục 2 (`Problem Definition`), khởi tạo repo GitHub, `src/workflow_controller.py` | **16,67%** |
| 2 | `25127062` | **Nguyễn Minh Huy** | Thuật toán cốt lõi & Bất biến toán học | Phần Pseudocode, công thức toán học & chứng minh bất biến trong Mục 6 (`Demo Application`), `src/settlement_engine.py` | **16,67%** |
| 3 | `25127427` | **Trương Cẩm Tú Nga** | Abstraction (Data Schema) · Báo cáo tổng hợp | Mục 5 (`Abstraction`), `src/models.py`, `src/reporting.py`, chủ trì biên tập & xuất **`Report.pdf`** | **16,67%** |
| 4 | `25127373` | **Nguyễn Nhật Thùy Khanh** | Flowchart trực quan & Giao diện Web Streamlit | Hệ thống Flowchart, State diagram & ảnh minh họa Mục 6 (`Demo Application`), giao diện `app.py` | **16,67%** |
| 5 | `25127301` | **Đậu Cao Dũng** | Dry-run Trace, Edge Cases & QA | Dry-run Trace tay An–Bình–Chi, ma trận Edge Cases, `tests/test_settlement.py` (`pytest`), QA toàn bộ `Report.pdf` | **16,67%** |
| 6 | `25127366` | **Nguyễn Diệp Vĩnh Khang** | Decomposition, Pattern Recognition & Chuẩn hóa đầu vào | Mục 3 (`Decomposition`), Mục 4 (`Pattern Recognition`), `data/sample_trip.json`, `src/validator.py` | **16,65%** |
| **Tổng** | | | **06 thành viên** | **Đủ 06 mục `Report.pdf` + Web App + Bộ test `pytest`** | **100,00%** |

> **Lưu ý minh chứng trong `Report.pdf`:** Kèm link repository GitHub, link Web App đã deploy, ảnh/bảng đối soát PR đã merge, lượt review chéo và số lượng commit của từng thành viên.

---

### Mục 2 (`Report.pdf`): `Problem Definition` *(Module 1 — Problem Analysis)*

#### 2.1. Phân tích trạng thái hiện tại vs Trạng thái kỳ vọng
* **Current State (Trạng thái hiện tại):** Hóa đơn và ảnh chuyển khoản nằm rời rạc trong lịch sử chat; người giữ sổ phải dò thủ công từng tin nhắn, tự nhớ ai ở mấy đêm, ai trả hộ ai, hoàn tiền về ví ai, dễ sai sót và khó giải trình khi có tranh chấp.
* **Desired State (Trạng thái kỳ vọng):** Có một quy trình chuẩn hóa biến dữ liệu chat rời rạc thành sổ cái có cấu trúc, tính toán chính xác đến từng đồng (`0đ` sai số), cho phép mọi thành viên rà soát và xác nhận đồng thuận trước khi xuất danh sách chuyển khoản tối ưu.

#### 2.2. Đủ 4 yếu tố bắt buộc của Problem Definition

1. **Identify Stakeholders (Các bên liên quan):**
   * **Người giữ sổ (Record-keeper):** Thu thập chứng từ, nhập liệu chuẩn hóa, xử lý thắc mắc và phát hành bảng quyết toán.
   * **Thành viên chuyến đi (Trip Participants — An, Bình, Chi):** Kiểm tra các khoản mình tham gia/chi hộ, nêu khiếu nại nếu sai và bấm xác nhận đồng thuận trước khi chốt sổ.
   * **Người chi hộ (Payers):** Người ứng tiền thanh toán trực tiếp cho dịch vụ (ví dụ: An trả tiền phòng, Chi trả hộ bữa tối).
   * **Người nhận tiền hoàn (Refund Recipients):** Người thực tế nhận lại khoản tiền hoàn từ nhà cung cấp (ví dụ: Bình nhận `200,000đ` hoàn tiền phòng dù An là người trả).
   * **Giảng viên & Trợ giảng (Evaluators):** Đánh giá tính chặt chẽ của tư duy tính toán, quy trình workflow, khả năng kiểm chứng và sản phẩm demo.

2. **Clarify Objectives (Mục tiêu cụ thể, đo lường & kiểm chứng được):**

| Mã mục tiêu | Tiêu chí đo lường cụ thể | Phương pháp kiểm chứng |
| :--- | :--- | :--- |
| **O1 — Chuẩn hóa chứng từ** | 100% giao dịch được ghi nhận phải có mã chứng từ (`proof_id`), người trả (`payer_id`) và trạng thái hợp lệ; tin thiếu dữ liệu bị chặn ở `Needs_Clarification`. | Kiểm tra qua `validator.py` với tập dữ liệu thiếu trường/thiếu chứng từ. |
| **O2 — Chính xác chi phí hỗn hợp** | Hỗ trợ đồng thời chia đều, chia theo trọng số (`2:1:1`), chia theo món (`line-item`), và phân bổ giảm giá (`Proportional` / `Equal`) với sai số làm tròn `0đ`. | So sánh kết quả tự động với bài toán trace tay An–Bình–Chi. |
| **O3 — Hạch toán đúng Refund chéo** | Tách biệt `Paid` và `RefundReceived` theo từng cá nhân; tính đúng chi phí ròng thực tế của giao dịch. | Test case tiền phòng `1,200,000đ` hoàn `200,000đ` cho Bình. |
| **O4 — Đồng thuận minh bạch** | 100% thành viên liên quan phải bấm `Approved` ở phiên bản dữ liệu mới nhất mới được phép khóa sổ (`Locked`). | Kiểm tra chuyển trạng thái State Machine khi còn `Pending` hoặc `Disputed`. |
| **O5 — Tối ưu chuyển khoản** | Xuất danh sách giao dịch chuyển tiền gồm tối đa `N - 1` lệnh (với `N` là số người có số dư khác `0`) và tổng tiền chuyển khớp 100% số dư ròng. | Kiểm tra bất biến tổng `NetBalance == 0` và đếm số lệnh đầu ra. |
| **O6 — Kiểm chứng toàn diện** | Bộ kiểm thử tự động đạt 100% pass trên tất cả ca tiêu chuẩn và ca biên. | Chạy `pytest -v tests/test_settlement.py`. |

3. **Define Inputs and Expected Outputs (Đầu vào & Đầu ra kỳ vọng):**

| Đầu vào (Inputs) | Đầu ra kỳ vọng (Expected Outputs) |
| :--- | :--- |
| • Danh sách thành viên (`participant_id`, `name`).<br/>• Chứng từ từ group chat: ảnh hóa đơn, ảnh CK (`proof_ref`), ghi chú văn bản.<br/>• Thông tin giao dịch: loại (`Expense` / `Refund`), người trả (`payer_id`), người nhận hoàn (`refund_recipient_id`), tổng tiền (`gross_amount`), giảm giá (`discount_amount`), quy tắc giảm giá (`Proportional` / `Equal`).<br/>• Chi tiết phân bổ: danh sách món riêng/chung (`LineItems`) hoặc trọng số (`weights_map`, ví dụ số đêm `2:1:1`).<br/>• Phản hồi rà soát từ từng thành viên (`Approved` / `Disputed` + ghi chú lý do). | • Bảng sổ cái chuẩn hóa kèm trạng thái hợp lệ từng chứng từ (`Valid` / `Needs_Clarification`).<br/>• Bảng giải trình chi tiết từng người theo từng giao dịch và từng món (`gross_share`, `discount_share`, `net_share`).<br/>• Bảng tổng hợp dòng tiền cá nhân: `TotalPaid`, `TotalRefundReceived`, `TotalFairShare`, `NetBalance`.<br/>• Nhật ký kiểm toán (`Audit Log`) & trạng thái đồng thuận của nhóm.<br/>• Danh sách lệnh chuyển khoản tối ưu (`From → To : Amount`) và trạng thái đã thanh toán (`Settled`). |

4. **State Constraints (Các ràng buộc & Giới hạn):**
   * **Bất biến bảo toàn tiền tệ:** Với mọi bộ dữ liệu hợp lệ, $\sum_{p} \text{NetBalance}[p] = 0$; toàn bộ số tiền xử lý theo số nguyên **VND** (không dùng số thực trôi nổi gây lệch `1đ`).
   * **Ràng buộc quy trình (Gate Constraints):** Không được phép tính quyết toán cuối nếu còn chứng từ ở trạng thái `Needs_Clarification` hoặc còn tranh chấp `Disputed`. Bất kỳ chỉnh sửa số liệu nào sau khi đã gửi duyệt đều phải tăng `version`, lưu `Audit Log` và đặt lại trạng thái duyệt của mọi thành viên.
   * **Ràng buộc kỹ thuật & phạm vi:** Hệ thống chạy ổn định bằng Python + Streamlit + dữ liệu JSON có cấu trúc; không tích hợp OCR tự động đọc chữ viết tay hay cổng thanh toán ngân hàng thật (ảnh hóa đơn chỉ lưu dưới dạng tham chiếu `proof_ref` để đối chiếu).

#### 2.3. Problem Analysis Framework & Pólya's Framework (tóm tắt đưa vào báo cáo)
* **What do we know?** Có 3 người (An, Bình, Chi), các khoản chi/hoàn/giảm giá cụ thể trong đề, các hóa đơn được gửi qua group chat.
* **What do we want?** Quy trình từng bước giúp nhóm thống nhất phần chia hợp lý và biết chính xác ai trả ai bao nhiêu.
* **What are the rules/constraints?** Chia theo mức sử dụng thực tế (số đêm, món ăn), hoàn tiền trừ đúng vào người nhận hoàn, giảm giá phân bổ nhất quán, phải có sự đồng thuận trước khi chốt.
* **What's missing?** Đề bài không nói rõ Chi có nằm trong `2` thực khách bữa tối hay không và giảm giá `40,000đ` chia tỷ lệ hay chia đều → Đã làm tường minh bằng cách tham số hóa `beneficiaries` và `discount_rule` trong thiết kế.
* **Pólya's Criterion ("How will I know when the problem is solved?"):** Khi mọi hóa đơn đều có chứng từ đối chiếu, tổng các `NetBalance` bằng `0`, 100% thành viên xác nhận `Approved`, và số lệnh chuyển tiền không vượt quá `N - 1`.

#### 2.4. Functional & Non-Functional Requirements
* **Functional Requirements:** `FR1` Nhập & kiểm tra chứng từ chat; `FR2` Ghi nhận Expense/Refund/Discount tách biệt `payer` và `refund_recipient`; `FR3` Chia theo trọng số & line-item; `FR4` Hỗ trợ `Proportional` / `Equal` discount + làm tròn tiền lẻ; `FR5` Quy trình Review / Dispute / Audit Log / Lock; `FR6` Tối ưu lệnh chuyển khoản.
* **Non-Functional Requirements:** `NFR1` Chính xác tuyệt đối (sai số `0đ`); `NFR2` Minh bạch & truy vết được mọi con số về tới từng món/chứng từ; `NFR3` Truy cập Web dễ dàng cho nhóm làm remote; `NFR4` Tách biệt logic khỏi UI để kiểm thử tự động 100%.

---

### Mục 3 (`Report.pdf`): `Decomposition` *(Module 2)*

#### 3.1. Cây phân rã bài toán (Decomposition Tree)

```mermaid
flowchart TD
    Root["Quyết toán chi phí chuyến đi chung<br/>(Chủ đề 9)"] --> D1["D1. Thu thập &<br/>Chuẩn hóa chứng từ"]
    Root --> D2["D2. Phân loại &<br/>Gán quy tắc chia"]
    Root --> D3["D3. Tính phần chia &<br/>Số dư ròng"]
    Root --> D4["D4. Kiểm duyệt &<br/>Cổng đồng thuận"]
    Root --> D5["D5. Khóa sổ &<br/>Tối ưu chuyển khoản"]

    D1 --> D1a["Gom hóa đơn / ảnh CK từ chat"]
    D1 --> D1b["Kiểm tra đủ trường & gắn proof_id"]
    D2 --> D2a["Tách Expense / Refund / Discount"]
    D2 --> D2b["Gán trọng số / Line-item món ăn"]
    D3 --> D3a["Phân bổ món, giảm giá & làm tròn"]
    D3 --> D3b["Tính NetBalance & kiểm tra tổng = 0"]
    D4 --> D4a["Hiển thị bảng giải trình cá nhân"]
    D4 --> D4b["Xử lý khiếu nại & ghi Audit Log"]
    D5 --> D5a["Khóa phiên bản (Lock)"]
    D5 --> D5b["Greedy Matching & theo dõi trả nợ"]
```

#### 3.2. Bảng phân rã chi tiết 5 phần

| Phần | Xử lý cốt lõi | Đầu ra bàn giao |
| :--- | :--- | :--- |
| **D1. Thu thập & Chuẩn hóa chứng từ** | Gom tin nhắn hóa đơn/CK từ chat; kiểm tra đủ thông tin bắt buộc (số tiền, người trả, bằng chứng `proof_id`, danh sách người hưởng). Nếu thiếu → gắn `Needs_Clarification` và hỏi lại người đăng. | Sổ nhật ký giao dịch thô đã chuẩn hóa (`Validated Transactions`), không còn mục thiếu chứng từ. |
| **D2. Phân loại & Gán quy tắc chia** | Gắn loại dòng tiền (`Expense`, `Refund`, `Discount`); tách riêng `payer_id` và `refund_recipient_id`; tách hóa đơn hỗn hợp thành từng `LineItem` (món riêng/món chung) hoặc gán trọng số (số đêm ở); chọn `discount_rule`. | Đặc tả quy tắc phân bổ hoàn chỉnh cho từng giao dịch và từng dòng món. |
| **D3. Tính phần chia & Số dư ròng** | Tính phần chịu cho từng dòng món, phân bổ giảm giá (`Proportional`/`Equal`), xử lý tiền lẻ (Largest Remainder); tổng hợp `Paid`, `RefundReceived`, `FairShare`, `NetBalance` cho mỗi thành viên; kiểm tra $\sum \text{NetBalance} = 0$. | Bảng phân bổ chi tiết từng người & Bảng số dư ròng đã qua kiểm tra bất biến. |
| **D4. Kiểm duyệt & Cổng đồng thuận** | Phát hành bảng giải trình tới từng thành viên; cho phép chọn `Approved` hoặc `Disputed` kèm ghi chú. Nếu có khiếu nại → ghi `Audit Log`, quay lại `D2/D3` sửa, tăng `version` và yêu cầu duyệt lại. | Trạng thái 100% thành viên `Approved` trên cùng `version` mới nhất. |
| **D5. Khóa sổ & Tối ưu quyết toán** | Khóa sổ (`Locked`) không cho sửa tiếp; chạy thuật toán ghép cặp người âm nhiều nhất với người dương nhiều nhất; cập nhật xác nhận đã chuyển tiền tới khi `Settled`. | Danh sách `≤ N - 1` lệnh chuyển khoản tối ưu & Báo cáo quyết toán cuối cùng. |

* **Quan hệ & Điều kiện chuyển bước (Gate Conditions):** `D1 → D2 → D3 → D4 → D5`. Không chuyển `D1 → D2` khi còn giao dịch `Needs_Clarification`; không chuyển `D4 → D5` khi chưa đủ `100% Approved`; mọi thay đổi dữ liệu ở `D2/D3` khi đang ở `D4` đều bắt buộc reset phiếu duyệt về `Pending`.

---

### Mục 4 (`Report.pdf`): `Pattern Recognition` *(Module 3)*

| Mã mẫu | Mẫu lặp lại nhận diện được | Quy tắc dùng chung (Generalized Rule) | Giới hạn / Ngoại lệ cần giữ |
| :---: | :--- | :--- | :--- |
| **P1** | **Chuẩn hóa đầu vào từ Group Chat** | `Tin nhắn/Ảnh → Trích xuất trường chuẩn + proof_id → Kiểm tra hợp lệ → (Hợp lệ / Needs_Clarification)`. | Không tự suy đoán người ăn hoặc số tiền khi hóa đơn bị mờ/thiếu; bắt buộc hỏi lại để xác nhận. |
| **P2** | **Ba mẫu dòng tiền cốt lõi** | Mọi sự kiện tài chính đều quy về 1 trong 3 loại: `Expense` (`+Paid`, `+FairShare`), `Refund` (`+RefundReceived`, `-Expense ròng`), `Discount` (`-GrossShare`). | Tiền hoàn luôn ghi vào `RefundReceived` của **đúng người nhận tiền**, không mặc định trừ vào `Paid` của người chi hộ ban đầu. |
| **P3** | **Phân bổ tổng quát theo trọng số $w_i$** | $\text{Share}_i = \text{Amount} \times \frac{w_i}{\sum_k w_k}$. Chia đều là trường hợp riêng $w_i = 1$; món riêng 1 người là $w_k = 1, w_{j \neq k} = 0$; ở nhiều đêm là $w_i = \text{nights}_i$. | Người có $w_i = 0$ (ví dụ người trả hộ nhưng không ăn) tuyệt đối không bị chia phần chi phí món đó. |
| **P4** | **Phân bổ giảm giá & Làm tròn tiền lẻ** | Tính phần giảm theo tỷ lệ `GrossShare` (`Proportional`) hoặc chia đều (`Equal`), rồi dùng **Largest Remainder** phân phối phần dư nguyên đồng cho các người có phần thập phân lớn nhất. | Tổng `NetShare` sau khi trừ giảm giá và làm tròn phải **bằng chính xác tuyệt đối** số tiền thực trả sau giảm. |
| **P5** | **Vòng lặp Đồng thuận & Audit Log** | `Đề xuất bảng chia → Thành viên rà soát → (Khiếu nại → Sửa + Lưu Audit Log + Reset duyệt) → 100% Đồng ý → Lock`. | Không bao giờ cho phép chỉnh sửa ngầm sau khi thành viên đã bấm Đồng ý mà không reset trạng thái duyệt. |
| **P6** | **Cân đối ròng & Ghép cặp nợ (Greedy)** | Cộng dồn tất cả giao dịch thành 1 vector `NetBalance` duy nhất cho toàn chuyến đi, tách nhóm Chủ nợ (`> 0`) và Con nợ (`< 0`), ghép cặp giảm dần theo trị tuyệt đối. | Bỏ qua mọi người có `NetBalance == 0`; không tạo giao dịch chuyển khoản lòng vòng giữa hai người cùng nhóm. |

> **Ý nghĩa tái sử dụng:** Nhờ 6 mẫu trên, hệ thống không chỉ giải được ví dụ An–Bình–Chi trong đề mà có thể xử lý bất kỳ chuyến đi `N` người, `M` hóa đơn nào với cùng một bộ quy tắc.

---

### Mục 5 (`Report.pdf`): `Abstraction` *(Module 4)*

#### 5.1. Lọc bỏ chi tiết thừa vs Giữ lại thông tin cốt lõi

* **Thông tin loại bỏ (Filtered Out):** Nội dung tán gẫu, sticker, giờ gửi tin nhắn chi tiết trong group chat; tên ngân hàng/số tài khoản đầy đủ trên ảnh chụp; màu sắc/định dạng hóa đơn giấy; tên quán ăn hay ghi chú cảm xúc không làm thay đổi phép chia.
* **Thông tin giữ lại (Essential Model):** Danh tính thành viên (`participant_id`), dòng tiền (`payer_id`, `refund_recipient_id`, `gross_amount`, `discount_amount`), danh sách món/trọng số (`LineItems` & `weights_map`), quy tắc giảm giá (`discount_rule`), mã chứng từ đối chiếu (`proof_ref`), và trạng thái đồng thuận (`Approvals_AuditLog`).

#### 5.2. Mô hình dữ liệu 5 thực thể cốt lõi (Data Schema)

| Thực thể | Các trường dữ liệu tối thiểu | Ghi chú thiết kế |
| :--- | :--- | :--- |
| **1. `Participants`** | `participant_id`, `name`, `active` | Danh sách thành viên tham gia quyết toán (ví dụ: `An`, `Binh`, `Chi`). |
| **2. `Transactions`** | `tx_id`, `tx_type` (`EXPENSE` / `REFUND`), `title`, `parent_tx_id`, `payer_id`, `refund_recipient_id`, `gross_amount`, `discount_amount`, `discount_rule` (`PROPORTIONAL` / `EQUAL`), `proof_ref`, `status` (`VALID` / `NEEDS_CLARIFICATION`) | `REFUND` gắn `parent_tx_id` trỏ về khoản chi gốc (ví dụ hoàn phòng `200k` trỏ về tiền phòng `1,200k`) và lưu riêng `refund_recipient_id`. |
| **3. `LineItems`** | `item_id`, `tx_id`, `item_name`, `amount`, `split_type` (`WEIGHTED` / `SHARED` / `INDIVIDUAL`), `weights_map` (`dict[participant_id, int]`) | Mọi giao dịch đều gồm ít nhất 1 `LineItem`. Tiền phòng dùng `WEIGHTED` với `{"An": 2, "Binh": 1, "Chi": 1}`. Bữa tối tách từng món riêng/chung. |
| **4. `Allocations`** | `tx_id`, `participant_id`, `gross_share`, `discount_share`, `net_share` | Bảng kết quả tính toán cho từng người trên từng giao dịch, là căn cứ giải trình minh bạch khi thành viên kiểm duyệt. |
| **5. `Approvals_AuditLog`** | `version`, `workflow_state`, `approvals` (`dict[participant_id, status]`), `audit_entries` (`[timestamp, actor, action, reason]`) | Kiểm soát state machine của Agreement Gate và lưu vết mọi chỉnh sửa/khiếu nại. |

#### 5.3. Ví dụ trừu tượng hóa (JSON biểu diễn 2 giao dịch của đề bài)

```json
{
  "participants": ["An", "Binh", "Chi"],
  "transactions": [
    {
      "tx_id": "TX01",
      "tx_type": "EXPENSE",
      "title": "Accommodation (4 nights total)",
      "payer_id": "An",
      "gross_amount": 1200000,
      "discount_amount": 0,
      "proof_ref": "receipt_hotel_01.jpg",
      "status": "VALID",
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
      "parent_tx_id": "TX01",
      "refund_recipient_id": "Binh",
      "gross_amount": 200000,
      "proof_ref": "bank_refund_02.png",
      "status": "VALID"
    },
    {
      "tx_id": "TX03",
      "tx_type": "EXPENSE",
      "title": "Dinner paid by Chi on behalf of 2 diners",
      "payer_id": "Chi",
      "gross_amount": 400000,
      "discount_amount": 40000,
      "discount_rule": "PROPORTIONAL",
      "proof_ref": "dinner_bill_03.jpg",
      "status": "VALID",
      "line_items": [
        {"item_id": "LI02", "item_name": "An individual dish", "amount": 180000, "split_type": "INDIVIDUAL", "weights_map": {"An": 1}},
        {"item_id": "LI03", "item_name": "Binh individual dish", "amount": 120000, "split_type": "INDIVIDUAL", "weights_map": {"Binh": 1}},
        {"item_id": "LI04", "item_name": "Shared dishes", "amount": 100000, "split_type": "SHARED", "weights_map": {"An": 1, "Binh": 1}}
      ]
    }
  ]
}
```

#### 5.4. Công thức & Bất biến toán học cốt lõi

Với mỗi thành viên $p$:
$$\text{NetBalance}[p] = \text{TotalPaid}[p] - \text{TotalRefundReceived}[p] - \text{TotalFairShare}[p]$$

* $\text{NetBalance}[p] > 0$: thành viên $p$ **được nhận lại** tiền.
* $\text{NetBalance}[p] < 0$: thành viên $p$ **phải trả thêm** tiền.
* **Bất biến kiểm chứng (Invariant):** $\sum_{p} \text{NetBalance}[p] = 0$.

---

### Mục 6 (`Report.pdf`): `Demo Application` *(Workflow, Pseudocode, Dry-run & Web App Streamlit)*

#### 6.1. Sơ đồ luồng Workflow tổng thể & State Machine Cổng đồng thuận

```mermaid
flowchart TD
    A["1. Nhập chứng từ từ Chat"] --> B{"Đủ trường & có proof_ref?"}
    B -- "Thiếu" --> B1["Needs_Clarification: Hỏi lại người đăng"] --> A
    B -- "Đủ" --> C["2. Phân loại Expense / Refund & gán LineItem / Weights"]
    C --> D["3. Tính FairShare, trừ Refund, kiểm tra Sum(Net) == 0"]
    D --> E["4. Cổng đồng thuận (Pending_Review)"]
    E --> F{"100% thành viên Approved?"}
    F -- "Có Disputed" --> F1["Ghi Audit Log, sửa mục lỗi, tăng version & reset duyệt"] --> C
    F -- "100% Approved" --> G["5. Lock sổ & chạy Greedy Debt Simplification"]
    G --> H["Hiển thị <= N-1 lệnh CK & cập nhật Settled"]
```

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Pending_Review: "Đủ chứng từ VALID & kiểm tra bất biến = 0"
    Pending_Review --> Disputed: "Có >= 1 thành viên khiếu nại"
    Disputed --> Draft: "Mở khóa sửa giao dịch + ghi Audit Log + tăng version"
    Pending_Review --> Locked: "100% thành viên bấm Approved"
    Locked --> Settled: "Tất cả lệnh chuyển khoản đã xác nhận hoàn tất"
    Settled --> [*]
```

#### 6.2. Pseudocode chuẩn học thuật

```text
ALGORITHM SettleSharedTripExpenses(participants, transactions):
  // Bước 1: Kiểm tra tính đầy đủ đầu vào
  FOR EACH tx IN transactions:
    IF tx.status == "NEEDS_CLARIFICATION" OR tx.proof_ref IS EMPTY:
      RETURN Error("Cannot settle while unclarified transactions exist")

  // Bước 2: Khởi tạo sổ cái cá nhân
  paid[p] <- 0, refund_rec[p] <- 0, fair_share[p] <- 0  FOR EACH p IN participants

  // Bước 3: Tính phân bổ cho từng giao dịch
  FOR EACH tx IN transactions:
    IF tx.tx_type == "EXPENSE":
      // Gắn tiền trả hộ vào người chi (kể cả khi người chi không ăn)
      effective_paid <- tx.gross_amount - tx.discount_amount
      paid[tx.payer_id] <- paid[tx.payer_id] + effective_paid

      // Gộp các khoản refund trỏ tới tx này để biết chi phí ròng của tx
      total_refund_on_tx <- SUM(r.gross_amount FOR r IN transactions WHERE r.parent_tx_id == tx.tx_id)
      net_tx_gross <- tx.gross_amount - total_refund_on_tx

      // Phân bổ theo trọng số từng LineItem (tỷ lệ co giãn nếu có refund trên tx)
      gross_shares <- AllocateLineItemsWithLargestRemainder(tx.line_items, net_tx_gross)
      discount_shares <- AllocateDiscount(gross_shares, tx.discount_amount, tx.discount_rule)

      FOR EACH p IN participants:
        fair_share[p] <- fair_share[p] + (gross_shares[p] - discount_shares[p])

    ELSE IF tx.tx_type == "REFUND":
      refund_rec[tx.refund_recipient_id] <- refund_rec[tx.refund_recipient_id] + tx.gross_amount

  // Bước 4: Tính NetBalance & kiểm tra bất biến
  FOR EACH p IN participants:
    net[p] <- paid[p] - refund_rec[p] - fair_share[p]
  ASSERT SUM(net[p] FOR p IN participants) == 0

  // Bước 5: Tối ưu chuyển khoản bằng Greedy Matching (sau khi Agreement Gate = Locked)
  creditors <- MAX_HEAP of (net[p], p) WHERE net[p] > 0
  debtors   <- MAX_HEAP of (-net[p], p) WHERE net[p] < 0
  transfers <- []
  WHILE creditors NOT EMPTY AND debtors NOT EMPTY:
    (c_amt, c_id) <- POP(creditors)
    (d_amt, d_id) <- POP(debtors)
    pay <- MIN(c_amt, d_amt)
    APPEND (from: d_id, to: c_id, amount: pay) TO transfers
    IF c_amt - pay > 0: PUSH (c_amt - pay, c_id) TO creditors
    IF d_amt - pay > 0: PUSH (d_amt - pay, d_id) TO debtors
  RETURN net, transfers
```

#### 6.3. Dry-run / Trace tay từng bước trên dữ liệu Chủ đề 9

1. **Giao dịch 1 & 2 — Tiền phòng + Hoàn tiền (`TX01` & `TX02`):**
   * An đã chi `1,200,000đ`; Bình nhận hoàn `200,000đ`.
   * Chi phí ròng tiền phòng = `1,200,000 - 200,000 = 1,000,000đ`.
   * Trọng số đêm ở (`2 : 1 : 1`, tổng `4` đêm → `250,000đ/đêm`):
     * **An:** `500,000đ` | **Bình:** `250,000đ` | **Chi:** `250,000đ`.
   * Số dư riêng tiền phòng (`Paid - RefundReceived - FairShare`):
     * **An:** `1,200,000 - 0 - 500,000 = +700,000đ`
     * **Bình:** `0 - 200,000 - 250,000 = -450,000đ`
     * **Chi:** `0 - 0 - 250,000 = -250,000đ` *(Tổng = `0` ✓)*

2. **Giao dịch 3 — Bữa tối (`TX03`, số liệu minh họa chuẩn hóa theo đúng cấu trúc đề):**
   * **Chi** trả hộ `360,000đ` (tổng món `400,000đ` trừ giảm giá `40,000đ`) cho 2 thực khách **An** và **Bình**:
     * Món riêng An: `180,000đ`; Món riêng Bình: `120,000đ`; Món chung (`1:1`): `100,000đ` (`50,000đ`/người).
     * Trước giảm giá: **An** `230,000đ`, **Bình** `170,000đ` (Tổng `400,000đ`).
   * Áp dụng giảm giá `40,000đ` theo quy tắc mặc định **`Proportional`**:
     * An được giảm `40,000 × (230,000 / 400,000) = 23,000đ` → Chịu `207,000đ`.
     * Bình được giảm `40,000 × (170,000 / 400,000) = 17,000đ` → Chịu `153,000đ`.

3. **Tổng hợp quyết toán toàn chuyến đi (khi `discount_rule = PROPORTIONAL`):**

| Thành viên | `TotalPaid` | `RefundReceived` | `FairShare` (Phòng + Tối) | `NetBalance` | Kết luận |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **An** | `1,200,000đ` | `0đ` | `500,000 + 207,000 = 707,000đ` | **`+493,000đ`** | Được nhận lại |
| **Bình** | `0đ` | `200,000đ` | `250,000 + 153,000 = 403,000đ` | **`-603,000đ`** | Phải trả thêm |
| **Chi** | `360,000đ` | `0đ` | `250,000 + 0 = 250,000đ` | **`+110,000đ`** | Được nhận lại |
| **Kiểm tra** | `1,560,000đ` | `200,000đ` | `1,360,000đ` | **`0đ` ✓** | Bảo toàn tiền |

* **Lệnh chuyển khoản tối ưu (`2 lệnh ≤ 3 - 1`):**
  1. **Bình → An:** `493,000đ`
  2. **Bình → Chi:** `110,000đ`

* **Ghi chú biến thể đã kiểm chứng (đưa vào phụ lục Trace & Test Cases):**
  * *Nếu nhóm chọn `discount_rule = EQUAL` (`20,000đ`/người):* An `+490,000đ`, Bình `-600,000đ`, Chi `+110,000đ` (Tổng `= 0` ✓).
  * *Nếu Chi là 1 trong 2 thực khách (ví dụ Chi & Bình ăn, thay `An` thành `Chi` trong `LineItems`):* An `+700,000đ`, Bình `-603,000đ`, Chi `-97,000đ` (Tổng `= 0` ✓).

#### 6.4. Kiến trúc Web App Python + Streamlit trên GitHub

```text
trip-expense-settler/
├── app.py                      # Giao diện Streamlit 4 tab (M02 - Khanh)
├── requirements.txt            # streamlit, pytest (M01 - Bình)
├── README.md                   # Giới thiệu, link live demo, hướng dẫn chạy (M01 + M05)
├── data/
│   └── sample_trip.json        # Dữ liệu mẫu An-Bình-Chi + các ca biên (M04 - Khang)
├── src/
│   ├── __init__.py
│   ├── models.py               # Dataclass 5 thực thể Schema (M05 - Nga)
│   ├── validator.py            # Kiểm tra thiếu trường/chứng từ -> NEEDS_CLARIFICATION (M04 - Khang)
│   ├── settlement_engine.py    # Chia trọng số, LineItem, Discount, Largest Remainder, Greedy (M06 - Huy)
│   ├── workflow_controller.py  # State machine Agreement Gate + Audit Log + Version reset (M01 - Bình)
│   └── reporting.py            # Bảng giải trình cá nhân & xuất báo cáo Markdown/CSV (M05 - Nga)
├── tests/
│   └── test_settlement.py      # Bộ kiểm thử pytest cho ca chuẩn + 10-12 edge cases (M03 - Dũng)
└── docs/
    ├── Report.md               # Bản thảo Markdown biên tập xuất Report.pdf (M05 + Cả nhóm)
    └── images/                 # Flowchart, State Diagram & ảnh chụp màn hình Web App (M02 + M05)
```

* **4 Tab chính trên giao diện Streamlit (`app.py`):**
  1. **Tab 1 — Sổ chứng từ & Nhập giao dịch:** Tải nhanh dữ liệu mẫu Chủ đề 9 hoặc thêm `Expense` / `Refund`; hiển thị cảnh báo đỏ nếu giao dịch đang ở trạng thái `Needs_Clarification`.
  2. **Tab 2 — Giải trình phân bổ từng người:** Xem chi tiết từng dòng món (`gross_share`, `discount_share`, `net_share`), đổi thử `Proportional` ↔ `Equal` để thấy số liệu cập nhật tức thời.
  3. **Tab 3 — Cổng đồng thuận & Audit Log:** Từng người (An, Bình, Chi) bấm `Approved` hoặc `Disputed` (nhập lý do); hiển thị thanh trạng thái (`Draft → Pending_Review → Disputed → Locked`) và lịch sử chỉnh sửa.
  4. **Tab 4 — Quyết toán & Chuyển khoản tối ưu:** Chỉ mở khóa khi 100% thành viên đã `Approved`; hiển thị bảng số dư ròng (`Sum == 0`) và danh sách lệnh chuyển khoản tối thiểu.
* **Triển khai từ xa (Remote Deployment):** Kết nối repo GitHub với **Streamlit Community Cloud** (miễn phí) để cả 6 thành viên và giảng viên mở trình duyệt kiểm tra trực tiếp mà không cần cài môi trường.

---

## 3. Phân Công Chi Tiết Cho 6 Thành Viên (Làm Việc Remote Trên GitHub)

Mỗi thành viên sở hữu **01 nhánh Git riêng**, **tệp code không chồng lấn** (tránh xung đột khi code song song), **01 phần báo cáo rõ ràng** và **01 người Review PR chéo**.

| Mã TV | Thành viên (MSSV) | Nhánh GitHub cá nhân | File Code sở hữu | Phần viết trong `Report.pdf` | Reviewer PR | Chiến lược kiểm soát rủi ro (theo hồ sơ Nhóm 3) |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| **M01** | **Nguyễn Phi Bảo Bình**<br/>`25127020` | `feature/m01-workflow-controller` | `README.md`, `requirements.txt`, `src/workflow_controller.py` | Mục 1 (`Group Member, Contribution` & Logbook) + Mục 2 (`Problem Definition` — đủ 4 yếu tố) | **M05 (Nga)** & **M06 (Huy)** | Đặt lịch Checkpoint nội bộ sớm hơn hạn thật `12h`; ghép cặp kỹ thuật với Huy (M06) để review phần State Machine. |
| **M06** | **Nguyễn Minh Huy**<br/>`25127062` | `feature/m06-settlement-engine` | `src/settlement_engine.py` | Phần công thức toán học, Pseudocode & chứng minh bất biến trong Mục 6 (`Demo Application`) | **M01 (Bình)** & **M03 (Dũng)** | Bảo vệ quỹ thời gian (`3–4h/tuần`): chỉ tập trung thuật toán cốt lõi, không giao việc hành chính hay dàn trang báo cáo. |
| **M05** | **Trương Cẩm Tú Nga**<br/>`25127427` | `feature/m05-schema-reporting` | `src/models.py`, `src/reporting.py`, `docs/Report.md` | Mục 5 (`Abstraction` — 5 thực thể Schema) + **Chủ trì biên tập & xuất `Report.pdf`** | **M06 (Huy)** & **M03 (Dũng)** | Tách quyền quyết định rạch ròi với M01: Nga chủ trì Schema & bố cục báo cáo; Bình chủ trì luồng nghiệp vụ & điều phối tiến độ. |
| **M02** | **Nguyễn Nhật Thùy Khanh**<br/>`25127373` | `feature/m02-streamlit-ui` | `app.py` | Flowchart tổng thể, State Diagram & ảnh chụp demo Web App trong Mục 6 (`Demo Application`) | **M04 (Khang)** & **M06 (Huy)** | Cung cấp sẵn contract hàm của `src/` từ Checkpoint 1 để Khanh làm giao diện độc lập, phát huy tính tự giác cao mà không quá tải. |
| **M03** | **Đậu Cao Dũng**<br/>`25127301` | `feature/m03-tests-qa` | `tests/test_settlement.py` | Bảng Dry-run Trace tay An–Bình–Chi, ma trận 10–12 Edge Cases & **QA toàn văn `Report.pdf`** | **M05 (Nga)** & **M06 (Huy)** | Giao rõ danh sách 10–12 ca kiểm thử & checklist QA cụ thể có hạn nộp từng mục, tránh yêu cầu mở gây quá tải khi thức khuya. |
| **M04** | **Nguyễn Diệp Vĩnh Khang**<br/>`25127366` | `feature/m04-input-validator` | `data/sample_trip.json`, `src/validator.py` | Mục 3 (`Decomposition`) & Mục 4 (`Pattern Recognition`) + ví dụ chuẩn hóa dữ liệu chat | **M01 (Bình)** & **M02 (Khanh)** | Chia thành **2 mốc nộp nhỏ bắt buộc** (Mốc 1: JSON mẫu + nháp Decomposition; Mốc 2: `validator.py` + hoàn thiện Pattern Recognition) do Bình kiểm tra giữa chặng. |

### Tiêu chí hoàn thành (Definition of Done — DoD) cho từng người
* **M01 (Bình):** Repo GitHub bảo vệ nhánh `main`; `workflow_controller.py` chặn khóa sổ nếu chưa 100% `Approved` hoặc khi sửa số liệu phải reset phiếu duyệt và ghi `Audit Log`; Mục 2 `Report.pdf` đủ 4 yếu tố chuẩn slide W02.
* **M06 (Huy):** `settlement_engine.py` chạy đúng với cả `WEIGHTED`, `SHARED`, `INDIVIDUAL`, `REFUND` chéo người, `PROPORTIONAL`/`EQUAL` discount, làm tròn `Largest Remainder`, và `Greedy Matching` ra `≤ N - 1` lệnh; không phụ thuộc `streamlit`.
* **M05 (Nga):** `models.py` đóng băng sớm ở Checkpoint 1 để cả nhóm bám theo; `reporting.py` xuất bảng giải trình rõ ràng; `Report.pdf` trình bày sạch đẹp, đủ 6 mục, có hình vẽ sắc nét.
* **M02 (Khanh):** Flowchart khớp 100% từng nhánh `if/else` với Pseudocode của Huy; `app.py` chạy mượt 4 tab cả trên localhost lẫn Streamlit Community Cloud.
* **M03 (Dũng):** Bộ `pytest` phủ tối thiểu 10 test cases (gồm ca chuẩn Chủ đề 9, biến thể Equal/Chi có ăn, tiền lẻ chia 3 bằng Largest Remainder, refund > chi, thiếu chứng từ `Needs_Clarification`, tranh chấp reset duyệt, kiểm tra bất biến `sum(net) == 0`).
* **M04 (Khang):** Đạt đúng cả 2 mốc nhỏ; `sample_trip.json` chứa đủ dữ liệu Chủ đề 9; `validator.py` bắt chính xác mọi trường hợp thiếu `proof_ref`, sai tổng `line_items`, trọng số âm hoặc rỗng.

---

## 4. Quy Trình Phối Hợp Remote Trên GitHub & Lộ Trình 3 Giai Đoạn

### 4.1. Quy ước làm việc GitHub (bắt buộc với 6/6 thành viên)
1. **Không push trực tiếp lên `main`:** Bật Branch Protection yêu cầu tạo **Pull Request (PR)** và có tối thiểu **01 Reviewer khác người viết** duyệt trước khi merge.
2. **Chuẩn Commit Message:** Dùng tiền tố `feat:`, `fix:`, `docs:`, `test:` (ví dụ: `feat(engine): implement largest remainder rounding for discount`).
3. **Chỉ tiêu minh chứng cá nhân:** Mỗi thành viên tạo tối thiểu **03 meaningful commits**, mở **01 PR** cho phần mình và review tối thiểu **01 PR** của bạn khác (lưu link làm bằng chứng cho Mục 1 của `Report.pdf`).
4. **Kiểm tra trước khi merge:** Toàn bộ PR chạm vào `src/` hoặc `data/` phải chạy `pytest -v` thành công trước khi bấm Merge.

### 4.2. Lộ trình 3 Giai đoạn *(tự điền ngày theo deadline thực tế)*

| Giai đoạn | Thời lượng gợi ý | Thời gian thực tế *(Nhóm tự điền)* | Công việc song song theo thành viên | Cổng kiểm soát (Checkpoint) |
| :--- | :---: | :--- | :--- | :--- |
| **Giai đoạn 1: Khung CT & Hợp đồng dữ liệu** | ~30% thời gian | Từ `.../..` đến `.../..` | • **M01 (Bình):** Tạo repo GitHub, khung thư mục, viết Mục 2 (`Problem Definition`).<br/>• **M05 (Nga):** Chốt Schema 5 thực thể (`src/models.py`) + khung Mục 5 (`Abstraction`).<br/>• **M06 (Huy):** Chốt chữ ký hàm (function signatures) của `settlement_engine.py` & công thức toán.<br/>• **M04 (Khang — Mốc 1):** Nộp `data/sample_trip.json` + nháp cây phân rã Mục 3 (`Decomposition`). | **Checkpoint 1 (Họp online 20 phút):**<br/>Đóng băng `models.py` + chữ ký hàm của `src/` để 4 nhánh code Giai đoạn 2 không lệch định dạng. |
| **Giai đoạn 2: Code song song, Flowchart & Kiểm thử** | ~45% thời gian | Từ `.../..` đến `.../..` | • **M06 (Huy):** Code `settlement_engine.py` + viết Pseudocode.<br/>• **M04 (Khang — Mốc 2):** Code `validator.py` + hoàn thiện Mục 3 & Mục 4 (`Pattern Recognition`).<br/>• **M01 (Bình):** Code `workflow_controller.py` + rà tiến độ Mốc 2 của Khang.<br/>• **M05 (Nga):** Code `reporting.py` + dựng khung `docs/Report.md`.<br/>• **M02 (Khanh):** Vẽ Flowchart/State Diagram + code `app.py` 4 tab.<br/>• **M03 (Dũng):** Trace tay số liệu đề + code `tests/test_settlement.py` (`pytest`). | **Checkpoint 2 (Merge & Test chéo):**<br/>Đối soát 4 chiều: **Schema (Nga) ↔ Flowchart (Khanh) ↔ Pseudocode (Huy) ↔ Trace/Pytest (Dũng)**; toàn bộ PR Giai đoạn 2 merge vào `main` và `pytest` đạt **100% pass**. |
| **Giai đoạn 3: Deploy Web, QA & Xuất `Report.pdf`** | ~25% thời gian | Từ `.../..` đến `.../..` | • **M02 (Khanh) & M01 (Bình):** Deploy repo lên Streamlit Community Cloud, kiểm tra link live, chụp ảnh minh họa 4 tab.<br/>• **M05 (Nga):** Ráp hoàn chỉnh 6 mục vào `docs/Report.md` và xuất **`Report.pdf`**.<br/>• **M03 (Dũng):** QA toàn văn `Report.pdf` (check số liệu, chính tả, khớp tên biến/sơ đồ với code).<br/>• **M01 (Bình):** Tổng hợp minh chứng GitHub (PR, commit, review) & chốt bảng % đóng góp 6/6 người ký xác nhận. | **Checkpoint 3 (Chốt nộp trước hạn ≥ 12h):**<br/>Kiểm tra lần cuối file `Report.pdf` + link GitHub + link Web App chạy thật → Nộp bài. |

---

## 5. Checklist Nghiệm Thu Cuối Cùng Trước Khi Nộp

- [ ] **Đủ 06 mục `Report.pdf` theo đúng thứ tự:** `Group Member, Contribution` → `Problem Definition` *(đủ Stakeholders, Objectives, Inputs/Outputs, Constraints)* → `Decomposition` → `Pattern Recognition` → `Abstraction` → `Demo Application`.
- [ ] **Giải quyết đủ 5 điểm gài Chủ đề 9:**
  - [ ] Chặn dữ liệu chat thiếu chứng từ bằng `Needs_Clarification`.
  - [ ] Hạch toán đúng tiền phòng `1,200,000đ` (An trả) và hoàn `200,000đ` (Bình nhận) → An `+700k`, Bình `-450k`, Chi `-250k`.
  - [ ] Chia theo trọng số `2:1:1` đêm ở.
  - [ ] Tách `payer` (`Chi`) khỏi `2` thực khách, chia từng món riêng/chung, xử lý giảm giá `40,000đ` (`Proportional` mặc định / hỗ trợ `Equal`) không lệch tiền lẻ.
  - [ ] Có Cổng đồng thuận (`Pending_Review → Disputed → Locked`) và `Audit Log`; đổi số liệu sau khi gửi duyệt buộc reset phiếu duyệt.
- [ ] **Kiểm chứng kỹ thuật:** `pytest -v` pass 100% (bao gồm bất biến $\sum \text{NetBalance} = 0$ và số lệnh chuyển khoản $\le N - 1$); Web App Streamlit chạy được từ xa qua link public.
- [ ] **Minh chứng GitHub Nhóm 3:** Cả 6 thành viên đều có branch riêng, ≥ 3 commits cá nhân, PR được review chéo và merge sạch vào `main`.
