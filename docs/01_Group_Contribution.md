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
| **Nguyễn Phi Bảo Bình (`25127020`)** | `main`, `feature/m01-workflow-controller` | `d6acbb8` (khung dự án & Data Contract); `b7e8153` (`WorkflowController`); `c7ca247` & `81da570` (23 unit tests Agreement Gate & hoàn thiện guards); `7fedf51` (Mục 1–2 báo cáo) | PR #1 `feature/m01-workflow-controller -> main` *(Reviewer: M02 Khanh)* |
| **Nguyễn Minh Huy (`25127062`)** | `feature/m06-settlement-engine` | *(Cập nhật hash commit sau khi merge PR)* | PR #6 `feature/m06-settlement-engine -> main` *(Reviewer: M03 Dũng)* |
| **Trương Cẩm Tú Nga (`25127427`)** | `feature/m05-schema` | *(Cập nhật hash commit sau khi merge PR)* | PR #3 `feature/m05-schema -> main` *(Reviewer: M04 Khang)* |
| **Nguyễn Nhật Thùy Khanh (`25127373`)** | `feature/m02-streamlit-ui` | *(Cập nhật hash commit sau khi merge PR)* | PR #4 `feature/m02-streamlit-ui -> main` *(Reviewer: M05 Nga)* |
| **Đậu Cao Dũng (`25127301`)** | `feature/m03-tests-qa` | *(Cập nhật hash commit sau khi merge PR)* | PR #5 `feature/m03-tests-qa -> main` *(Reviewer: M01 Bình)* |
| **Nguyễn Diệp Vĩnh Khang (`25127366`)** | `feature/m04-input-validator` | *(Cập nhật hash commit sau khi merge PR)* | PR #2 `feature/m04-input-validator -> main` *(Reviewer: M06 Huy)* |

> **Vòng review PR chéo đã thống nhất:** Bình kiểm Dũng · Dũng kiểm Huy · Huy kiểm Khang · Khang kiểm Nga · Nga kiểm Khanh · Khanh kiểm Bình.
