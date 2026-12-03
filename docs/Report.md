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
<!-- TODO(M02 - Khanh): Chèn sơ đồ Flowchart tổng thể và State Diagram Cổng đồng thuận -->

### 6.2. Core Algorithm & Pseudocode
<!-- TODO(M06 - Huy): Chèn Pseudocode thuật toán chia trọng số, Largest Remainder, NetBalance và Greedy Matching -->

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

#### Test matrix and verification status

| Group | Cases | Expected |
|---|---:|---|
| Canonical, Equal, payer as diner, cross refund, allocations | 5 | Exact balances and shares |
| Largest Remainder | 4 | Integer allocations, no rounding drift |
| Discount | 2 | Correct proportional/equal shares |
| Debt settlement | 3 | Zero residual and at most N−1 transfers for N>0 |
| Valid ledger | 1 | No validation issues |
| Invalid ledger | 9 | Validation issue for missing proof, clarification, wrong total, negative/empty weights, unknown payer, excess refund, unknown parent, duplicate transaction |

Baseline archive d6acbb891b978a09193cdefc28a934bd73865e5f: `python -m pytest -v` returned **2 passed, 24 skipped**. The two passed tests are existing model smoke tests. M03 tests await implementation of M06 and M04. No official integration pass is claimed. Workflow transition tests are owned by M01 in the current README; M03 will review those results during integration QA.

Use Case supplement (proposed): [specification](M03_Use_Case_Specification.md).

### 6.4. Streamlit Web Application Screenshots
<!-- TODO(M02 - Khanh & M05 - Nga): Chèn ảnh chụp 4 tab giao diện Streamlit đang chạy thực tế -->
