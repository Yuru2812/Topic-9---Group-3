# Báo Cáo Dự Án: Chủ Đề 9 — Settling Shared Trip Expenses

> **Môn học:** CSC10014 – Tư duy tính toán (Computational Thinking)  
> **Nhóm thực hiện:** Nhóm 3 (06 thành viên)  
> **Repository GitHub:** https://github.com/Yuru2812/Topic-9---Group-3  
> **Live Web App (Streamlit):** Chạy trực tiếp qua `streamlit run app.py` (sẵn sàng deploy từ nhánh `main` trên Streamlit Community Cloud)

---

## 1. Group Member, Contribution

### 1.1. Bảng phân công và tỷ lệ đóng góp (Nhóm 3 — CSC10014)

| STT | MSSV | Họ và tên | Vai trò chính | Nhánh GitHub | Công việc & Sản phẩm phụ trách | Tỷ lệ đóng góp |
| :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| 1 | `25127020` | **Nguyễn Phi Bảo Bình** | Trưởng nhóm · Kiến trúc Workflow & Cổng đồng thuận | `feature/m01-workflow-controller` | Khởi tạo khung repo & hợp đồng dữ liệu trên `main`; cài đặt `src/workflow_controller.py` (Agreement Gate + Audit Log) và `tests/test_workflow_controller.py` (23 unit tests); viết Mục 1 & Mục 2 (`Problem Definition`); review PR & điều phối nhóm. | **16,67%** |
| 2 | `25127062` | **Nguyễn Minh Huy** | Thuật toán cốt lõi & Bất biến toán học | `feature/m06-settlement-engine` | Cài đặt `src/settlement_engine.py` (chia trọng số, LineItem, phân bổ giảm giá `Proportional`/`Equal`, làm tròn `Largest Remainder`, xử lý Refund chéo người, Greedy Debt Simplification); viết Pseudocode & chứng minh bất biến $\sum \text{NetBalance} = 0$ trong Mục 6. | **16,67%** |
| 3 | `25127427` | **Trương Cẩm Tú Nga** | Abstraction (Data Schema) & Chủ trì Báo cáo | `feature/m05-schema` | Thiết kế Schema 5 thực thể (`src/models.py`), cài đặt `src/reporting.py` (bảng giải trình & xuất báo cáo); viết Mục 5 (`Abstraction`); chủ trì tổng hợp `docs/Report.md` và xuất `Report.pdf`. | **16,67%** |
| 4 | `25127373` | **Nguyễn Nhật Thùy Khanh** | Flowchart trực quan & Giao diện Web Streamlit | `feature/m02-streamlit-ui` | Thiết kế Flowchart chi tiết & State Diagram; hoàn thiện giao diện Web 4 tab `app.py` trên Streamlit; chuẩn bị sơ đồ & ảnh minh họa 4 tab cho Mục 6. | **16,67%** |
| 5 | `25127301` | **Đậu Cao Dũng** | Dry-run Trace, Edge Cases & QA | `feature/m03-tests-qa` | Thực hiện Dry-run Trace tay kịch bản An–Bình–Chi và biến thể; hoàn thiện `tests/test_settlement.py` (`pytest`), đặc tả Use Case & QA Checklist; kiểm tra chéo số liệu & QA toàn văn `Report.pdf`. | **16,67%** |
| 6 | `25127366` | **Nguyễn Diệp Vĩnh Khang** | Decomposition, Pattern Recognition & Validator | `feature/m04-input-validator` | Chuẩn hóa dữ liệu mẫu `data/sample_trip.json`; cài đặt `src/validator.py` kiểm tra chứng từ chat & gắn `NEEDS_CLARIFICATION`; viết Mục 3 (`Decomposition`) & Mục 4 (`Pattern Recognition`). | **16,65%** |
| **Tổng** | | | **06 thành viên** | | **Hoàn thành đầy đủ `Report.pdf` (06 mục) + Web App Streamlit + Bộ test `pytest`** | **100,00%** |

### 1.2. Nhật ký minh chứng GitHub (Team Logbook)

| Thành viên | Nhánh làm việc | Commit tiêu biểu đã ghi nhận | Pull Request & Review chéo |
| :--- | :--- | :--- | :--- |
| **Nguyễn Phi Bảo Bình (`25127020`)** | `main`, `feature/m01-workflow-controller` | `d6acbb8`, `b7e8153`, `c7ca247`, `7fedf51`, `c1d3921`, `81da570`, `73ec5cf` | PR #1 merged (`8d8180b`, Reviewer: M02 Khanh) |
| **Nguyễn Minh Huy (`25127062`)** | `feature/m06-settlement-engine` | `b720296`, `b4ec903`, `263a6c9`, `ddd495b`, `cd3a341`, `c658a5f`, `896ffea` | PR #6 merged (`f1535e9`, Reviewer: M03 Dũng) |
| **Trương Cẩm Tú Nga (`25127427`)** | `feature/m05-schema` | `d2fa392`, `b416859`, `8e4b828` | PR #3 merged (`e583728`, Reviewer: M04 Khang) |
| **Nguyễn Nhật Thùy Khanh (`25127373`)** | `feature/m02-streamlit-ui` | `8aa4a0a`, `976385e`, `3e71823`, `c920e25`, `ea66f8c`, `cb19487`, `db1df6c` | PR #4 merged (`228fe4e`, Reviewer: M05 Nga) |
| **Đậu Cao Dũng (`25127301`)** | `feature/m03-tests-qa` | `ebd850d`, `d614800`, `01780f2`, `20a239c` | PR #5 merged (`fcf801d`, Reviewer: M01 Bình) |
| **Nguyễn Diệp Vĩnh Khang (`25127366`)** | `feature/m04-input-validator` | `40086dd`, `3f2cba1`, `07b62b0`, `7e064c9`, `c63b29e` | PR #2 merged (`bf58dd8`, Reviewer: M06 Huy) |

> **Vòng review PR chéo đã thống nhất:** Bình kiểm Dũng (`PR #5`) · Dũng kiểm Huy (`PR #6`) · Huy kiểm Khang (`PR #2`) · Khang kiểm Nga (`PR #3`) · Nga kiểm Khanh (`PR #4`) · Khanh kiểm Bình (`PR #1`).

---

## 2. Problem Definition

### 2.1. Bối cảnh bài toán & Khoảng cách trạng thái (Current State vs Desired State)

Trong một chuyến đi chung, các thành viên thường gửi ảnh hóa đơn và ảnh chụp màn hình chuyển khoản rải rác trong nhóm chat. Sau chuyến đi, người giữ sổ phải tự tổng hợp chứng từ, dò xem ai tham gia khoản nào và tính số tiền mỗi người phải trả hoặc được nhận lại. Trong kịch bản Chủ đề 9, bài toán xuất hiện đồng thời nhiều tình huống thực tế dễ gây nhầm lẫn:
* **Tiền phòng:** An đã trả `1,200,000đ`, nhưng khoản hoàn `200,000đ` lại chuyển vào tài khoản của **Bình**; đồng thời An ở `2` đêm, còn Bình và Chi mỗi người ở `1` đêm.
* **Bữa tối:** Chi trả hộ hóa đơn bữa tối cho `2` thực khách, trong đó có **món riêng**, **món chung**, và khoản **giảm giá `40,000đ`**.

| Trạng thái hiện tại (Current State) | Trạng thái kỳ vọng (Desired State) |
| :--- | :--- |
| • Chứng từ và tin nhắn giải thích nằm rời rạc trên group chat, dễ sót hoặc thiếu người hưởng.<br/>• Tính nhẩm thủ công dễ nhầm lẫn giữa **người chi hộ**, **người nhận tiền hoàn** và **người sử dụng dịch vụ**.<br/>• Không có bước rà soát có cấu trúc trước khi chốt sổ, dẫn đến tranh cãi hoặc phải tính lại nhiều lần. | • Mọi chứng từ được chuẩn hóa vào một sổ cái thống nhất, gắn `proof_ref` và chặn các mục thiếu thông tin (`NEEDS_CLARIFICATION`).<br/>• Chi phí chia đúng theo trọng số/món ăn, hạch toán chuẩn khoản hoàn chéo người và phân bổ giảm giá minh bạch (`0đ` sai số).<br/>• Có **Cổng đồng thuận (Agreement Gate)** để cả nhóm duyệt trước khi khóa sổ và xuất tối đa `N - 1` lệnh chuyển khoản tối ưu. |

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

### 2.3. Problem Analysis Framework & Pólya's Framework

* **What do we know?** Nhóm có 3 thành viên (`An`, `Bình`, `Chi`); An trả phòng `1,200,000đ` nhưng Bình nhận hoàn `200,000đ`; số đêm ở theo tỷ lệ `2:1:1`; Chi trả hộ bữa tối cho 2 thực khách gồm món riêng, món chung và giảm giá `40,000đ`.
* **What do we want?** Một workflow rõ ràng giúp người giữ sổ chuẩn hóa dữ liệu chat, tính phần chia công bằng, để cả nhóm đồng ý phần chia rồi mới chốt ai trả ai bao nhiêu.
* **What are the rules or constraints?** Tiền hoàn ghi nhận cho đúng người nhận (`Bình`) đồng thời giảm chi phí chung của phòng; món riêng tính cho đúng người ăn; không chốt nợ khi còn thành viên chưa đồng ý.
* **What's missing (Các điểm chưa tường minh trong đề & cách giải quyết)?** Đề bài chưa nêu đích danh 2 thực khách bữa tối là ai (Chi có ăn hay chỉ trả hộ 2 người khác) và chưa chốt quy tắc chia khoản giảm giá `40,000đ`. Hệ thống giải quyết bằng cách **tham số hóa** hoàn toàn: tách `payer_id` khỏi `LineItem.weights_map` (mặc định Dry-run: Chi trả hộ cho An và Bình, nếu Chi là một trong hai thực khách chỉ cần thay đổi `weights_map`) và mặc định chia giảm giá theo tỷ lệ `PROPORTIONAL` (cho phép chuyển sang `EQUAL` khi nhóm thống nhất).
* **Pólya's Criterion ("Làm sao biết bài toán đã được giải xong?"):** Khi 100% chứng từ đạt `VALID`, $\sum \text{NetBalance}[p] = 0$, 100% thành viên đã bấm `APPROVED` trên phiên bản dữ liệu mới nhất, và bảng chuyển khoản tối ưu (`≤ N - 1` lệnh) đã được khóa sổ.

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

---

## 3. Decomposition

Nhóm chia bài toán quyết toán chi phí chuyến đi thành năm phần. Mỗi phần có đầu ra để bước sau sử dụng và để người giữ sổ kiểm tra lại khi thành viên có thắc mắc.

```mermaid
flowchart TD
    ROOT["Quyết toán chi phí chuyến đi chung"]
    ROOT --> D1["D1. Thu thập và chuẩn hóa"]
    ROOT --> D2["D2. Phân loại và gán quy tắc chia"]
    ROOT --> D3["D3. Tính phần chia và số dư"]
    ROOT --> D4["D4. Rà soát và đồng thuận"]
    ROOT --> D5["D5. Khóa sổ và thanh toán"]
    D1 --> D1A["Gom hóa đơn, ảnh chuyển khoản"]
    D1 --> D1B["Nhập trường chuẩn và kiểm tra chứng từ"]
    D2 --> D2A["Ghi khoản chi và liên kết khoản hoàn"]
    D2 --> D2B["Gán dòng món, trọng số và giảm giá"]
    D3 --> D3A["Tính chi phí ròng và phần chia"]
    D3 --> D3B["Đối soát tổng số dư bằng 0"]
    D4 --> D4A["Gửi bảng chia để duyệt"]
    D4 --> D4B["Xử lý khiếu nại và ghi nhật ký"]
    D5 --> D5A["Khóa phiên bản đã duyệt"]
    D5 --> D5B["Lập và xác nhận lệnh chuyển khoản"]
```

| Phần | Công việc | Đầu ra |
| --- | --- | --- |
| D1. Thu thập và chuẩn hóa | Người giữ sổ đọc tin nhắn, hóa đơn, ảnh chuyển khoản. Nhập trường bắt buộc và mã đối chiếu `proof_ref`. Validator chỉ rõ trường cần bổ sung. | Sổ giao dịch đã kiểm tra và danh sách mục cần làm rõ. |
| D2. Phân loại và gán quy tắc | Gắn loại `EXPENSE` hoặc `REFUND`. Khoản hoàn trỏ về giao dịch gốc và lưu người nhận thực tế. Gán trọng số cho từng dòng chi phí và quy tắc giảm giá cho khoản chi. | Giao dịch có thông tin phân bổ đầy đủ. |
| D3. Tính phần chia và số dư | Tính phần từng người theo dòng chi phí, phân bổ giảm giá và làm tròn đến đồng. Tổng hợp tiền đã trả, tiền nhận hoàn và phần phải chịu rồi kiểm tra tổng số dư bằng 0. | Bảng giải trình theo giao dịch và số dư ròng của từng người. |
| D4. Rà soát và đồng thuận | Các thành viên xem bảng chia của cùng một phiên bản. Khi sửa số liệu do khiếu nại, người giữ sổ ghi lý do, tăng phiên bản và đưa phiếu duyệt về `Pending`. | Phiên bản có đủ `Approved` của mọi thành viên cần duyệt. |
| D5. Khóa sổ và thanh toán | Khóa phiên bản đã duyệt trước khi ghép người còn nợ với người cần nhận tiền. Theo dõi xác nhận chuyển khoản đến khi hoàn tất. | Danh sách chuyển khoản và trạng thái quyết toán. |

Các bước đi theo thứ tự D1 → D2 → D3 → D4 → D5. Giao dịch ở `NEEDS_CLARIFICATION` giữ sổ tại D1. Khi có khiếu nại, giao dịch đã chỉnh sửa được kiểm tra lại từ D1 rồi tính lại bảng chia. D5 chỉ mở khi mọi thành viên liên quan đã duyệt cùng phiên bản.

### Ví dụ chuẩn hóa tin nhắn

Hai trường hợp dưới đây minh họa bước D1 trên cùng một nội dung giả lập. Người giữ sổ tra bảng thành viên để dùng các ID `An`, `Binh`, `Chi` và nhập số tiền theo đơn vị đồng.

| Tin nhắn và chứng từ | Sau khi nhập vào sổ | Kết quả |
| --- | --- | --- |
| An nhắn “Mình đã trả 1.200.000đ tiền phòng. Mình ở hai đêm, Bình và Chi mỗi người một đêm”, kèm ảnh hóa đơn. | `payer_id = An`, `gross_amount = 1200000`, trọng số `An: 2, Binh: 1, Chi: 1`, `proof_ref = receipt_hotel_01.jpg`. | `VALID` khi các trường và ảnh đã được đối chiếu. D2 dùng dòng tiền phòng với kiểu `WEIGHTED`. |
| An gửi cùng nội dung và quên đính kèm ảnh hóa đơn. | Giữ nguyên người trả, số tiền và trọng số. Trường `proof_ref` còn thiếu. | `NEEDS_CLARIFICATION`. Người giữ sổ hỏi “An gửi lại ảnh hóa đơn phòng 1.200.000đ giúp mình nhé?”. Giao dịch chờ xác nhận rồi mới đi tiếp. |

---

## 4. Pattern Recognition

| Mẫu nhận diện | Quy tắc dùng lại | Áp dụng cho Topic 9 |
| --- | --- | --- |
| P1. Chuẩn hóa chứng từ | Từ tin nhắn và ảnh, nhập các trường chuẩn rồi kiểm tra. Dữ liệu mờ, thiếu ảnh hoặc thiếu người hưởng được đưa vào danh sách cần làm rõ. | Tiền phòng thiếu `proof_ref` phải chờ An bổ sung. |
| P2. Phân biệt chi, hoàn tiền và giảm giá | Khoản chi ghi tiền vào người trả. Khoản hoàn giảm chi phí ròng của giao dịch gốc và ghi riêng số tiền vào người nhận hoàn. Giảm giá là thuộc tính của khoản chi. | An vẫn có `Paid` là 1.200.000đ, Bình có `RefundReceived` là 200.000đ. Chi phí phòng ròng còn 1.000.000đ. |
| P3. Dùng trọng số cho nhiều cách chia | Với tổng trọng số dương, phần của một người bằng số tiền nhân trọng số người đó rồi chia tổng trọng số. Dòng chia đều dùng trọng số bằng nhau. Dòng món riêng chỉ có một người với trọng số dương. | Phòng dùng `2:1:1`, lần lượt ra 500.000đ, 250.000đ và 250.000đ sau hoàn. Trong ví dụ bữa tối, Chi trả tiền còn trọng số món thuộc về An và Bình. |
| P4. Phân bổ giảm giá và làm tròn | Phân bổ giảm giá theo tỷ lệ phần tiền trước giảm hoặc chia đều theo quy tắc nhóm chọn. Dùng phần dư lớn nhất để phân hết số đồng còn thiếu sau khi làm tròn. | Theo tỷ lệ, An được giảm 23.000đ và Bình 17.000đ. Tổng phần chia bữa tối sau giảm là 360.000đ. |
| P5. Duyệt lại khi dữ liệu thay đổi | Dùng cùng vòng lặp xem bảng chia, phản hồi, sửa, lưu nhật ký và duyệt lại. Điều kiện khóa sổ là tất cả phiếu `Approved` cùng thuộc phiên bản hiện hành. | Nếu một người báo món chung bị gán nhầm, người giữ sổ sửa lại và cả nhóm duyệt lại bảng mới. |
| P6. Ghép cặp theo số dư ròng | Cộng tất cả giao dịch để ra một số dư cho mỗi người. Ghép người có số dư âm với người có số dư dương và bỏ qua số dư bằng 0. Với `N` số dư khác 0, cách ghép này cho tối đa `N - 1` lệnh khi `N > 0`. | Trong ví dụ mặc định, Bình chuyển An 493.000đ và Chi 110.000đ. Tổng số dư trước chuyển khoản bằng 0. |

> Đề cho biết Chi trả hộ hai thực khách và bữa tối có giảm giá 40.000đ (*Topic.pdf*, trang 3). Nhóm dùng An và Bình làm hai thực khách trong ví dụ, với món riêng 180.000đ và 120.000đ, món chung 100.000đ. Tên tệp trong `proof_ref` là mã minh họa dùng trong dữ liệu mẫu.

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
    FS --> MORE{"Còn tx chưa duyệt?"}
    R1 --> MORE
    MORE -- "Có (tx kế tiếp)" --> T
    MORE -- "Không (hết tx)" --> NET["3. NetBalance[p] = Paid[p] - RefundReceived[p] - FairShare[p]"]
    NET --> INV{"Kiểm tra bất biến:<br/>SUM(NetBalance[p]) == 0?"}
    INV -- "Sai" --> ERR_INV["Lỗi bất biến bảo toàn tiền"] --> I
    INV -- "Đúng (= 0)" --> GATE["4. Mở Cổng đồng thuận (DRAFT -> PENDING_REVIEW, version v)"]
    GATE --> AP{"100% thành viên APPROVED?"}
    AP -- "Có DISPUTED / Chủ sổ mở sửa" --> D1["Mở khóa sửa (-> DRAFT):<br/>version += 1, reset duyệt PENDING & ghi Audit Log"] --> I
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

#### Công thức phân bổ

Với một khoản tiền nguyên `A` và trọng số không âm `w[p]`, phần chia ban đầu của thành viên `p` là:

$$q_p = \left\lfloor \frac{A \times w[p]}{\sum_k w[k]} \right\rfloor$$

Phần dư tử số là `r[p] = (A × w[p]) mod Σw`. Sau khi tính `q[p]`, phân phối từng đồng còn thiếu cho thành viên có `r[p]` lớn nhất; nếu bằng nhau, ưu tiên `participant_id` theo thứ tự từ điển. Nhờ đó, tổng phần chia luôn đúng bằng `A`, không dùng số thực và kết quả lặp lại ổn định.

Với mỗi `EXPENSE`, phân bổ từng `LineItem` theo `weights_map` rồi cộng thành `gross_share[p]`. Refund phải trỏ tới một expense tồn tại; gọi `R` là tổng refund của expense đó, yêu cầu `R <= gross_amount - discount_amount`. Nếu `R > 0`, phân bổ lại `gross_amount - R` theo tỷ lệ `gross_share` ban đầu. Phân bổ discount trên phần gross sau refund:

* `PROPORTIONAL`: dùng phần gross làm trọng số.
* `EQUAL`: chia đều cho thành viên có `gross_share > 0`. Nếu phần discount làm `net_share[p] < 0`, dữ liệu bị từ chối.

Hàm dùng chung `compute_tx_gross_shares(tx, refunds_for_tx, participants)` thực hiện đúng thứ tự này. Validator cần dùng hàm đó khi kiểm tra discount để tránh hai module áp dụng cách làm tròn khác nhau.

$$net\_share[p] = gross\_share[p] - discount\_share[p]$$

$$NetBalance[p] = TotalPaid[p] - TotalRefundReceived[p] - TotalFairShare[p]$$

Trong đó, `TotalPaid` cộng `gross_amount - discount_amount` vào người trả; `TotalRefundReceived` cộng tiền refund vào đúng người nhận; `TotalFairShare` cộng `net_share` của các expense.

#### Pseudocode

```text
FUNCTION AllocateLargestRemainder(amount, weights):
  REQUIRE amount is a non-negative integer
  REQUIRE every weight is a non-negative integer and SUM(weights) > 0
  total_weight <- SUM(weights[p] FOR EACH p)
  allocated <- 0
  FOR EACH p IN participant_id ascending:
    (share[p], remainder[p]) <- DIVMOD(amount * weights[p], total_weight)
    allocated <- allocated + share[p]
  remaining <- amount - allocated
  FOR EACH p IN FIRST remaining participants ordered by
      remainder[p] descending, participant_id ascending:
    share[p] <- share[p] + 1
  ASSERT SUM(share.values) == amount
  RETURN share

FUNCTION ComputeSettlement(participants, transactions):
  REQUIRE participant IDs are unique and at least one participant is active
  FOR EACH tx IN transactions:
    IF tx.status != VALID OR tx.proof_ref is empty:
      RETURN Error("Unclarified transaction")
    IF tx.tx_type == EXPENSE:
      REQUIRE 0 <= tx.discount_amount <= tx.gross_amount
      REQUIRE tx.payer_id is an active participant
      REQUIRE tx.line_items is not empty
      REQUIRE SUM(item.amount FOR item IN tx.line_items) == tx.gross_amount
      REQUIRE every item has non-negative amount and valid positive-sum weights
      REQUIRE every participant in item.weights_map is active
    ELSE IF tx.tx_type == REFUND:
      REQUIRE tx.gross_amount > 0
      REQUIRE tx.refund_recipient_id is an active participant
      REQUIRE tx.parent_tx_id references an EXPENSE, otherwise Error("Orphan refund")
    ELSE:
      RETURN Error("Unsupported transaction type")
  FOR EACH expense:
    REQUIRE SUM(refund.gross_amount for refunds linked to expense)
            <= expense.gross_amount - expense.discount_amount

  paid[p] <- 0, refund_received[p] <- 0, fair_share[p] <- 0
    FOR EACH active participant p
  FOR EACH tx IN transactions:
    IF tx.tx_type == EXPENSE:
      paid[tx.payer_id] <- paid[tx.payer_id]
                           + tx.gross_amount - tx.discount_amount
      gross_share <- zero for every active participant
      FOR EACH item IN tx.line_items:
        item_share <- AllocateLargestRemainder(item.amount, item.weights_map)
        gross_share <- gross_share + item_share
      refund_total <- SUM(refund.gross_amount linked to tx)
      IF refund_total > 0:
        gross_share <- AllocateLargestRemainder(
          tx.gross_amount - refund_total, gross_share
        )
      IF tx.discount_amount == 0:
        discount_share <- zero for every active participant
      ELSE IF tx.discount_rule == PROPORTIONAL:
        discount_share <- AllocateLargestRemainder(
          tx.discount_amount, gross_share
        )
      ELSE IF tx.discount_rule == EQUAL:
        eligible[p] <- 1 WHERE gross_share[p] > 0
        discount_share <- AllocateLargestRemainder(tx.discount_amount, eligible)
        IF any discount_share[p] > gross_share[p]:
          RETURN Error("Equal discount creates a negative net share")
      FOR EACH active participant p:
        fair_share[p] <- fair_share[p] + gross_share[p] - discount_share[p]
    ELSE:
      refund_received[tx.refund_recipient_id] <-
        refund_received[tx.refund_recipient_id] + tx.gross_amount

  FOR EACH active participant p:
    net[p] <- paid[p] - refund_received[p] - fair_share[p]
  ASSERT SUM(net.values) == 0
  RETURN net

FUNCTION SimplifyDebts(net):
  REQUIRE SUM(net.values) == 0
  creditors <- max-heap ordered by balance descending, participant_id ascending
    where balance > 0
  debtors <- max-heap ordered by ABS(balance) descending, participant_id ascending
    where balance < 0
  transfers <- empty list
  WHILE creditors and debtors are not empty:
    (credit, receiver) <- POP_MAX(creditors)
    (debt, payer) <- POP_MAX(debtors)
    payment <- MIN(credit, debt)
    APPEND (payer, receiver, payment) TO transfers
    PUSH credit - payment back if it is positive
    PUSH debt - payment back if it is positive
  ASSERT both heaps are empty
  RETURN transfers
```

#### Chứng minh các bất biến

**Bảo toàn tiền khi phân bổ.** Largest Remainder khởi đầu bằng các phần nguyên `q[p]`; số đồng còn thiếu bằng `A - Σq[p]`. Thuật toán cộng đúng số đồng còn thiếu vào các phần dư lớn nhất, nên `Σ gross_share = A`. Phân bổ discount cùng cách bảo đảm `Σ discount_share = discount_amount`. Với mỗi expense, tổng fair share sau refund là `gross_amount - refund_total - discount_amount`.

**Tổng số dư ròng bằng 0.** Gọi `G` là tổng `gross_amount` của các expense, `D` là tổng discount và `R` là tổng refund. Tổng tiền thực trả là `TotalPaid = G - D`; tổng tiền refund nhận là `TotalRefundReceived = R`; theo phép chia ở trên, `TotalFairShare = G - R - D`. Do đó:

$$\sum_p NetBalance[p] = (G-D)-R-(G-R-D)=0$$

Refund luôn được trừ khỏi tổng tiền quyết toán và ghi cho đúng `refund_recipient_id`; refund không được tham chiếu expense hoặc vượt số tiền thực chi sẽ bị từ chối trước khi tính.

**Greedy Matching dùng không quá `N - 1` lệnh.** Gọi `N` là số người có số dư khác 0. Mỗi lệnh ghép một người nợ với người được nhận số tiền `min(debt, credit)`, vì vậy ít nhất một trong hai số dư về 0 và bị loại khỏi các heap. Ở lệnh cuối, tổng số dư còn lại bằng 0 nên người nợ cuối và người nhận cuối triệt tiêu cùng lúc. Vì vậy, không quá `N - 1` lệnh được tạo; nếu `N = 0`, danh sách chuyển khoản rỗng.

### 6.3. Dry-run Verification & Edge Cases
Nguồn: Topic.pdf, trang 3; Topic09_KeHoach_Nhom3.md, mục 1.2 và 6.3. Đơn vị: VND nguyên.
#### 1. Dữ liệu và giả định
An trả phòng 1.200.000; Bình nhận hoàn 200.000; số người-đêm An/Bình/Chi = 2/1/1. Nhóm đã chọn chia theo trọng số, không phải chia riêng từng đêm. Bữa tối minh họa: An và Bình ăn, Chi trả hộ; món An 180.000, món Bình 120.000, món chung 100.000; giảm giá 40.000. Giá món và danh tính thực khách là giả định của kế hoạch, không có trong đề gốc.
#### 2. TX01 + TX02: tiền phòng và hoàn tiền
Chi phí ròng = 1.200.000 − 200.000 = 1.000.000. Tổng trọng số = 4. Phần chịu: An = 1.000.000 × 2/4 = 500.000; Bình và Chi = 250.000/người. Khoản hoàn ghi vào người nhận Bình, không trừ vào tiền An đã chi.

| Thành viên | Paid | Refund | FairShare | NetBalance |
|---|---|---|---|---|
| An | 1.200.000 | 0 | 500.000 | +700.000 |
| Bình | 0 | 200.000 | 250.000 | −450.000 |
| Chi | 0 | 0 | 250.000 | −250.000 |
Tổng NetBalance = 0. Nếu chỉ có tiền phòng: Bình trả An 450.000; Chi trả An 250.000.
#### 3. TX03: bữa tối
Chi thanh toán 400.000 − 40.000 = 360.000. Món chung chia đều 50.000/người. An có gross share 230.000; Bình 170.000; Chi 0. Giảm theo tỷ lệ: An = 40.000 × 230.000/400.000 = 23.000; Bình = 17.000. Chi không phải thực khách nên phần chịu bằng 0.

| Người | Món riêng | Món chung | Giảm giá | NetShare |
|---|---|---|---|---|
| An | 180.000 | 50.000 | 23.000 | 207.000 |
| Bình | 120.000 | 50.000 | 17.000 | 153.000 |
| Chi | 0 | 0 | 0 | 0 |
#### 4. Tổng hợp toàn chuyến
NetBalance = TotalPaid − RefundReceived − FairShare. Dương: nhận tiền; âm: trả tiền.

| Người | TotalPaid | Refund | FairShare | NetBalance |
|---|---|---|---|---|
| An | 1.200.000 | 0 | 707.000 | +493.000 |
| Bình | 0 | 200.000 | 403.000 | −603.000 |
| Chi | 360.000 | 0 | 250.000 | +110.000 |
| Tổng | 1.560.000 | 200.000 | 1.360.000 | 0 |
Sau khi tất cả Approved cùng version: Bình → An 493.000; Bình → Chi 110.000. Số dư sau lệnh 1: An 0, Bình −110.000, Chi +110.000; sau lệnh 2: tất cả 0. Hai lệnh bằng N−1 với N=3 người khác 0.
#### 5. Biến thể và làm tròn
Equal: mỗi thực khách giảm 20.000; An chịu bữa tối 210.000, Bình 150.000; số dư toàn chuyến An +490.000, Bình −600.000, Chi +110.000. Nếu Chi thay An làm thực khách, số dư lần lượt +700.000, −603.000, −97.000 (Proportional).
Largest Remainder: 100 đồng chia 3 trọng số bằng nhau. Phần nguyên 33,33,33; còn 1 đồng. Với quy ước hòa phần dư ưu tiên ID tăng dần, A nhận 34, B và C nhận 33. Tổng đúng 100.
#### 6. Kiểm chứng workflow
Draft v1 → Pending_Review → An Approved → Bình Disputed (lý do) → sửa có audit, Draft v2, tất cả Pending → gửi duyệt lại → mọi thành viên Approved v2 → Locked → xác nhận từng lệnh → Settled. Không được khóa khi còn thiếu duyệt; không nhận duyệt v1; không sửa khi Locked. Đây là trace kỳ vọng, không phải nhật ký thao tác thật của nhóm.

#### Ma trận kiểm thử và trạng thái xác minh

| Nhóm kiểm thử M03 | Số ca | Kết quả kỳ vọng |
| --- | ---: | --- |
| Kịch bản chuẩn, Equal, người trả cũng ăn, hoàn tiền chéo, phân bổ | 5 | Số dư và phần chịu chính xác |
| Largest Remainder | 4 | Phân bổ số nguyên, không lệch do làm tròn |
| Giảm giá | 2 | Phân bổ theo tỷ lệ hoặc chia đều chính xác |
| Quyết toán công nợ | 3 | Số dư về 0, không quá N−1 lệnh với N > 0 |
| Sổ giao dịch hợp lệ | 1 | Không có lỗi xác thực |
| Sổ giao dịch không hợp lệ | 9 | Phát hiện thiếu chứng từ, cần làm rõ, sai tổng, trọng số âm/rỗng, người trả không tồn tại, hoàn vượt mức, giao dịch gốc không tồn tại, giao dịch trùng |
| QA04, QA05 và tổng số dư khác 0 | 3 | Hoàn tiền kèm giảm giá, chặn phần chịu âm, từ chối tổng khác 0 |

Kết quả kiểm thử trên nhánh M03 trước khi gộp toàn bộ PR là `98 passed in 0.30s` ([M03_Test_Results.txt](M03_Test_Results.txt)). Sau khi merge đủ 6/6 PR lên `main` (`fcf801d`), kết quả chạy `pytest` cho toàn bộ dự án đạt **`118 passed in 0.21s`** (0 lỗi, 0 bỏ qua).

Kiểm thử chuyển trạng thái workflow thuộc M01; kết quả trên phản ánh bộ test tự động cho toàn bộ các module lõi (`models`, `validator`, `settlement_engine`, `workflow_controller`, `reporting`), kết hợp với ảnh kiểm thử thủ công UI ở Mục 6.4.

Tài liệu Use Case bổ sung: [M03_Use_Case_Specification.md](M03_Use_Case_Specification.md) & [M03_Use_Case_Diagram.svg](M03_Use_Case_Diagram.svg).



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

* **Triển khai Streamlit Community Cloud:** Kết nối repository `Yuru2812/Topic-9---Group-3`, nhánh `main`, tệp khởi chạy `app.py`.
