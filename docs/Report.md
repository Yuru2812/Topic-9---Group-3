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
      IF tx.discount_rule == PROPORTIONAL:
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
<!-- TODO(M03 - Dũng): Chèn bảng trace tay số liệu An–Bình–Chi, biến thể Equal/Chi có ăn và ma trận Edge Cases + kết quả pytest -->

### 6.4. Streamlit Web Application Screenshots
<!-- TODO(M02 - Khanh & M05 - Nga): Chèn ảnh chụp 4 tab giao diện Streamlit đang chạy thực tế -->
