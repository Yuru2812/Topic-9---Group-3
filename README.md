# Topic 9 — Settling Shared Trip Expenses (Nhóm 3)

> **Môn học:** CSC10014 – Tư duy tính toán (Computational Thinking)  
> **Chủ đề 9:** Settling Shared Trip Expenses (Quyết toán chi phí chuyến đi chung)  
> **Hình thức:** Làm việc từ xa qua GitHub — `Report.pdf` (06 mục) + Web App **Python & Streamlit**

---

## 1. Bắt đầu nhanh cho 5 thành viên (Quick Start)

Mỗi thành viên **tuyệt đối không code trực tiếp lên `main`**. Thực hiện theo đúng 4 lệnh sau trên máy cá nhân:

```bash
# 1. Clone repo và đi vào thư mục dự án
git clone https://github.com/Yuru2812/Topic-9---Group-3.git
cd Topic-9---Group-3

# 2. Tạo nhánh cá nhân theo đúng bảng phân công bên dưới
git checkout -b feature/m0X-ten-nhanh-cua-ban

# 3. Cài đặt thư viện
pip install -r requirements.txt

# 4. Kiểm tra test và chạy thử giao diện Web Streamlit
pytest -v
streamlit run app.py
```

---

## 2. Phân công 6 thành viên & Quyền sở hữu file (Tránh Conflict)

| Mã TV | Họ và tên (MSSV) | Nhánh GitHub cá nhân | File Code phụ trách | Mục viết trong `docs/Report.md` | Reviewer PR |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **M01** | **Nguyễn Phi Bảo Bình** (`25127020`) | `feature/m01-workflow-controller` | `src/workflow_controller.py`, `tests/test_workflow_controller.py` | Mục 1 (`Group Member, Contribution`) & Mục 2 (`Problem Definition`) | M02 (Khanh) |
| **M06** | **Nguyễn Minh Huy** (`25127062`) | `feature/m06-settlement-engine` | `src/settlement_engine.py` | Pseudocode, công thức toán & chứng minh bất biến (Mục 6) | M03 (Dũng) |
| **M05** | **Trương Cẩm Tú Nga** (`25127427`) | `feature/m05-schema-reporting` | `src/models.py` *(đã chốt khung)*, `src/reporting.py`, `docs/Report.md` | Mục 5 (`Abstraction`) & **Chủ trì biên tập + xuất `Report.pdf`** | M04 (Khang) |
| **M02** | **Nguyễn Nhật Thùy Khanh** (`25127373`) | `feature/m02-streamlit-ui` | `app.py`, `docs/images/*` | Flowchart, State Diagram & ảnh chụp demo Web App (Mục 6) | M05 (Nga) |
| **M03** | **Đậu Cao Dũng** (`25127301`) | `feature/m03-tests-qa` | `tests/test_settlement.py` | Dry-run Trace tay An–Bình–Chi, Edge Cases & QA toàn văn | M01 (Bình) |
| **M04** | **Nguyễn Diệp Vĩnh Khang** (`25127366`) | `feature/m04-input-validator` | `data/sample_trip.json`, `src/validator.py` | Mục 3 (`Decomposition`) & Mục 4 (`Pattern Recognition`) | M06 (Huy) |

> **Vòng review PR chéo đã thống nhất:** **Bình → Dũng → Huy → Khang → Nga → Khanh → Bình** *(mũi tên chỉ người review: Bình kiểm Dũng, Dũng kiểm Huy, Huy kiểm Khang, Khang kiểm Nga, Nga kiểm Khanh, Khanh kiểm Bình)*.

---

## 3. Hợp đồng dữ liệu & Quy tắc đã thống nhất (Frozen Contract)

Cả nhóm bám sát `src/models.py` và `data/sample_trip.json` đã khóa trên `main`:

1. **Tách độc lập `payer_id` và `beneficiaries`:** Tiền trả hộ ghi vào `Paid[payer_id]`, phần sử dụng tính riêng qua `LineItem.weights_map` (ví dụ: Chi trả hộ bữa tối cho 2 thực khách An & Bình, hoặc bất kỳ 2 người nào trong `weights_map`).
2. **Xử lý hoàn tiền (Refund) lệch người chi:** Khoản hoàn `200,000đ` cho Bình (`TX02`, `parent_tx_id = "TX01"`) làm giảm chi phí ròng của `TX01` xuống `1,000,000đ`, đồng thời cộng vào `RefundReceived["Binh"]`.
3. **Quy tắc giảm giá `40,000đ`:** Mặc định dùng `DiscountRule.PROPORTIONAL` (chia theo tỷ lệ giá trị món trước giảm giá + làm tròn `Largest Remainder`), đồng thời hỗ trợ chuyển sang `DiscountRule.EQUAL` ở bước rà soát.
4. **Bất biến kiểm chứng:** $\sum_p \text{NetBalance}[p] = 0$, với $\text{NetBalance}[p] = \text{Paid}[p] - \text{RefundReceived}[p] - \text{FairShare}[p]$.
5. **Cổng đồng thuận:** Chỉ được khóa sổ (`LOCKED`) và quyết toán (`SETTLED`) khi 100% thành viên ở trạng thái `APPROVED` trên phiên bản dữ liệu mới nhất.

---

## 4. Quy ước GitHub khi chạy nước rút

* Mỗi thành viên tạo tối thiểu **03 meaningful commits** trên nhánh riêng, mở **01 Pull Request** vào `main` và review ít nhất **01 PR** của thành viên khác.
* Quy ước commit: `feat(...)`, `fix(...)`, `docs(...)`, `test(...)`.
* Trước khi mở PR, chạy `pytest -v` đảm bảo không làm hỏng test hiện có.
* Xem kế hoạch bóc tách chi tiết tại [docs/Topic09_KeHoach_Nhom3.md](docs/Topic09_KeHoach_Nhom3.md).
