## 1. Group Member, Contribution

### 1.1. Bảng phân công và tỷ lệ đóng góp dự kiến (Nhóm 3 — CSC10014)

| STT | MSSV | Họ và tên | Vai trò chính | Nhánh GitHub | Công việc & Sản phẩm phụ trách | Tỷ lệ đóng góp |
| :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| 1 | `25127020` | **Nguyễn Phi Bảo Bình** | Trưởng nhóm · Kiến trúc Workflow & Cổng đồng thuận | `feature/m01-workflow-controller` | Khởi tạo khung repo & hợp đồng dữ liệu trên `main`; cài đặt `src/workflow_controller.py` (Agreement Gate + Audit Log) và `tests/test_workflow_controller.py` (23 unit tests); viết Mục 1 & Mục 2 (`Problem Definition`) của báo cáo; review PR & điều phối nhóm. | **16,67%** |
| 2 | `25127062` | **Nguyễn Minh Huy** | Thuật toán cốt lõi & Bất biến toán học | `feature/m06-settlement-engine` | Cài đặt `src/settlement_engine.py` (chia trọng số, LineItem, phân bổ giảm giá `Proportional`/`Equal`, làm tròn `Largest Remainder`, xử lý Refund chéo người, Greedy Debt Simplification); viết Pseudocode & chứng minh bất biến $\sum \text{NetBalance} = 0$ trong Mục 6. | **16,67%** |
| 3 | `25127427` | **Trương Cẩm Tú Nga** | Abstraction (Data Schema) & Chủ trì Báo cáo | `feature/m05-schema` | Thiết kế Schema 5 thực thể (`src/models.py`), cài đặt `src/reporting.py` (bảng giải trình & xuất báo cáo); viết Mục 5 (`Abstraction`); chủ trì tổng hợp `docs/Report.md` và xuất `Report.pdf`. | **16,67%** |
| 4 | `25127373` | **Nguyễn Nhật Thùy Khanh** | Flowchart trực quan & Giao diện Web Streamlit | `feature/m02-streamlit-ui` | Thiết kế Flowchart chi tiết & State Diagram; hoàn thiện giao diện Web 4 tab `app.py` trên Streamlit; deploy Streamlit Community Cloud và chụp ảnh minh họa cho Mục 6. | **16,67%** |
| 5 | `25127301` | **Đậu Cao Dũng** | Dry-run Trace, Edge Cases & QA | `feature/m03-tests-qa` | Thực hiện Dry-run Trace tay kịch bản An–Bình–Chi và biến thể; hoàn thiện bộ kiểm thử `tests/test_settlement.py` (`pytest`); kiểm tra chéo số liệu & QA toàn văn `Report.pdf`. | **16,67%** |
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

> **Vòng review PR chéo đã thống nhất:** Bình kiểm Dũng · Dũng kiểm Huy · Huy kiểm Khang · Khang kiểm Nga · Nga kiểm Khanh · Khanh kiểm Bình.
