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
