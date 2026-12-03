# QA Checklist & Issue Log
Phạm vi M03: kiểm tra, ghi nhận lỗi và đề xuất; không sửa module do thành viên khác sở hữu.
## 1. Checklist nghiệm thu (chờ mã nguồn và báo cáo chính thức)
| ID | Tiêu chí | Trạng thái |
| --- | --- | --- |
| Q01 | Report đủ 6 mục đúng thứ tự, contribution có minh chứng | Chờ |
| Q02 | Problem Definition có stakeholder, objective, I/O, constraints | Chờ |
| Q03 | Decomposition không thiếu/chồng chức năng; khớp workflow | Chờ |
| Q04 | Pattern Recognition có quy tắc tổng quát và ngoại lệ | Chờ |
| Q05 | Abstraction khớp schema và JSON thật | Chờ |
| Q06 | Pseudocode/flowchart khớp engine và state machine | Chờ |
| Q07 | Dry-run đúng dữ liệu, ghi rõ giả định bữa tối | Đã đối chiếu kế hoạch |
| Q08 | 27 ca M03 và bộ test hiện có | Đã chạy; 98 passed in 0.30s (HEAD a15e86d) |
| Q09 | UI chặn submit khi chứng từ thiếu; không xuất lệnh trước lock | Chờ |
| Q10 | UI sửa dữ liệu reset duyệt; khiếu nại lưu audit | Chờ |
| Q11 | UI xác nhận đủ lệnh mới Settled; không sửa khi khóa | Chờ |
| Q12 | CSV khớp bảng số dư; link deploy và ảnh demo thật | Chờ |
| Q13 | Use Case khớp quyền actor và tính năng thật | Chờ |
| Q14 | PR, review, commit và tỷ lệ đóng góp được xác nhận | Chờ |
## 2. Nhật ký vấn đề phát hiện khi đọc kế hoạch
| ID | Vấn đề / mức độ | Đề xuất / người phối hợp |
| --- | --- | --- |
| QA01 | Greedy gọi là tối thiểu tuyệt đối; cao | Chỉ ghi ≤ N−1; Huy/Bình |
| QA02 | 4 đêm dễ hiểu nhầm 4 đêm lịch; thấp | Ghi 4 người-đêm; Nga/Khang |
| QA03 | Đề không cho giá món hay danh tính thực khách; cao | Ghi rõ dữ liệu giả định; Nga |
| QA04 | Refund và discount cùng hóa đơn chưa thống nhất thứ tự; cao | Chốt quy tắc giảm trước, hoàn sau hoặc quy tắc khác có chứng minh; Huy |
| QA05 | Equal có thể làm phần chịu âm; cao | Từ chối hoặc yêu cầu đổi quy tắc; Huy/Bình |
| QA06 | Demo theo session không bảo đảm nhiều người duyệt độc lập; cao | Ghi rõ mô phỏng; Khanh/Bình |
| QA07 | proof_ref không xác thực được chứng từ thật; vừa | Phân biệt kiểm tra cấu trúc và đối soát thủ công; Khang |
Các vấn đề trên là nhận xét QA, chưa có xác nhận đã sửa từ nhóm. Không tự thay đổi mã nguồn của người phụ trách.
## 3. Biểu mẫu ghi lỗi và minh chứng
Mỗi lỗi ghi: ID, commit SHA, môi trường, bước tái hiện, input, expected, actual, mức độ, người phụ trách, trạng thái, link PR, kết quả retest. Minh chứng lần chạy hiện tại được ghi ở cuối tài liệu.
Kiểm tra thủ công UI theo UC01–UC08, chụp màn hình trước/sau, không dùng ảnh giả làm minh chứng. Chạy pytest -v tests/test_settlement.py tại thư mục gốc repo và lưu output.

Kết quả kiểm thử mới nhất: `98 passed in 0.30s`; không có ca thất bại hoặc bị bỏ qua. Kiểm thử trên nhánh M03 sau khi đồng bộ `origin/main` (8d8180b), HEAD trước commit cập nhật: `a15e86d`. Nhật ký: [M03_Test_Results.txt](M03_Test_Results.txt).

QA04, QA05 và tổng số dư khác 0: đã bổ sung ca kiểm thử hồi quy; xem nhật ký lần chạy trên.
