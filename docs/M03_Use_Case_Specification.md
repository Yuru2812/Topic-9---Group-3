# Use Case Specification
Phạm vi: ứng dụng mô phỏng Topic 9, không OCR, không chuyển khoản ngân hàng thật. Hai actor là vai trò nghiệp vụ; một người có thể kiêm cả hai. Prototype chưa xác thực danh tính hoặc đồng bộ đa thiết bị.
## 1. Use Case Diagram
Sơ đồ: M03_Use_Case_Diagram.svg. Các đường nối là association; không dùng include/extend cho thứ tự thời gian hay điều kiện trước. UC06 có điều kiện tất cả Approved; UC05 quay lại UC02 khi sửa.
## 2. Đặc tả
## UC01 – Manage ledger
Actor: Record-keeper.
Preconditions: Draft hoặc chưa khóa.
Main Flow: Nhập chứng từ và giao dịch; khai báo payer, beneficiaries, line items và proof_ref; lưu bản ghi.
Alternative Flow: Thiếu trường hoặc chứng từ: gắn Needs_Clarification, yêu cầu bổ sung.
Postconditions: Sổ cái được cập nhật; nếu sửa bản đã duyệt thì reset duyệt.
## UC02 – Validate & submit
Actor: Record-keeper.
Preconditions: Draft; có dữ liệu giao dịch.
Main Flow: Kiểm tra cấu trúc, tổng tiền, trọng số, refund; tính phân bổ và bất biến; gửi duyệt.
Alternative Flow: Dữ liệu sai hoặc tổng dư khác 0: từ chối gửi duyệt.
Postconditions: Pending_Review; kết quả có version.
## UC03 – Review allocations
Actor: Trip participant.
Preconditions: Có bản phân bổ hợp lệ.
Main Flow: Xem từng món, khoản giảm, hoàn tiền và phần chịu; đối chiếu chứng từ.
Alternative Flow: Thông tin không đủ: yêu cầu người giữ sổ giải trình hoặc dùng UC04.
Postconditions: Thành viên có thông tin để quyết định; chưa tự động Approved.
## UC04 – Approve / dispute
Actor: Trip participant.
Preconditions: Pending_Review hoặc Disputed; đúng version.
Main Flow: Chọn Approved hoặc Disputed; nếu tranh chấp nhập lý do; lưu quyết định và audit.
Alternative Flow: Version cũ hoặc thiếu lý do tranh chấp: từ chối.
Postconditions: Cập nhật trạng thái duyệt; tranh chấp ngăn khóa.
## UC05 – Revise ledger
Actor: Record-keeper.
Preconditions: Chưa Locked/Settled.
Main Flow: Đọc lý do; sửa dữ liệu/quy tắc; lưu lý do và audit; tăng version, reset Pending; quay lại UC02.
Alternative Flow: Bản đã khóa: từ chối sửa; dữ liệu sai phải bổ sung.
Postconditions: Draft mới, duyệt cũ không còn hiệu lực.
## UC06 – Lock & generate transfers
Actor: Record-keeper.
Preconditions: Pending_Review, tất cả Approved đúng version; dữ liệu hợp lệ.
Main Flow: Kiểm tra cổng đồng thuận; khóa; ghép con nợ/chủ nợ; hiển thị lệnh.
Alternative Flow: Thiếu duyệt hoặc còn tranh chấp: chặn; không nợ: Settled không cần lệnh.
Postconditions: Locked với lệnh hợp lệ, hoặc Settled nếu không nợ.
## UC07 – Confirm transfers
Actor: Record-keeper.
Preconditions: Locked; lệnh chưa xác nhận.
Main Flow: Đối chiếu chứng từ chuyển thực tế; xác nhận lệnh; cập nhật audit; kiểm tra còn lệnh không.
Alternative Flow: ID sai hoặc lệnh đã xác nhận: từ chối.
Postconditions: Locked nếu còn lệnh; Settled nếu đã xác nhận hết.
## UC08 – Export results / audit
Actor: Record-keeper; Trip participant.
Preconditions: Có dữ liệu tương ứng để xuất.
Main Flow: Chọn bảng phân bổ hoặc audit; khi đã khóa có thể xuất bảng quyết toán.
Alternative Flow: Chưa khóa: không xuất lệnh/quyết toán cuối; thiếu dữ liệu thì thông báo.
Postconditions: Tệp báo cáo được tải, không thay đổi ledger.
## 3. Traceability
UC01–02: D1/D2, FR1–FR3; UC03: D3/D4, FR3–FR4; UC04–05: D4, FR5; UC06–07: D5, FR6; UC08: NFR2. Quan hệ này là đề xuất đối chiếu kế hoạch, cần nhóm xác nhận khi tích hợp.
