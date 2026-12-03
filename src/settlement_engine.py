"""Core settlement & debt simplification engine for Topic 9.

Phụ trách chính: M06 - Nguyễn Minh Huy (nhánh feature/m06-settlement-engine).
Nhiệm vụ: Thuật toán chia trọng số, LineItem, phân bổ giảm giá, Largest Remainder,
hạch toán Refund chéo người và Greedy Debt Simplification.
"""

from __future__ import annotations

import heapq
from collections.abc import Iterable, Mapping, Sequence

from src.models import (
    Allocation,
    DiscountRule,
    Transfer,
    Transaction,
    TripLedger,
    TxType,
)


def _validate_amount(amount: int, name: str) -> None:
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError(f"{name} must be an integer amount in VND")
    if amount < 0:
        raise ValueError(f"{name} must be non-negative")


def allocate_with_largest_remainder(
    total_amount: int, weights_map: dict[str, int]
) -> dict[str, int]:
    """Split integer VND by weights, with deterministic remainder assignment."""
    _validate_amount(total_amount, "total_amount")
    if not isinstance(weights_map, Mapping) or not weights_map:
        raise ValueError("weights_map must be a non-empty mapping")

    for participant_id, weight in weights_map.items():
        if not isinstance(participant_id, str) or not participant_id:
            raise ValueError("participant IDs in weights_map must be non-empty strings")
        if isinstance(weight, bool) or not isinstance(weight, int):
            raise TypeError(f"weight for {participant_id!r} must be an integer")
        if weight < 0:
            raise ValueError(f"weight for {participant_id!r} must be non-negative")

    total_weight = sum(weights_map.values())
    if total_weight <= 0:
        raise ValueError("weights_map must contain at least one positive weight")

    result: dict[str, int] = {}
    remainders: list[tuple[int, str]] = []
    allocated = 0
    for participant_id in sorted(weights_map):
        share, remainder = divmod(
            total_amount * weights_map[participant_id], total_weight
        )
        result[participant_id] = share
        allocated += share
        remainders.append((remainder, participant_id))

    leftover = total_amount - allocated
    ordered_remainders = sorted(remainders, key=lambda item: (-item[0], item[1]))
    for _, participant_id in ordered_remainders[:leftover]:
        result[participant_id] += 1

    if sum(result.values()) != total_amount:
        raise ArithmeticError("largest-remainder allocation did not conserve the amount")
    return result


def compute_tx_gross_shares(
    tx: Transaction,
    refunds_for_tx: Sequence[Transaction],
    participants: Iterable[str],
) -> dict[str, int]:
    """Allocate an expense's post-refund gross across participants.

    The order is fixed: allocate each line item, aggregate by participant, then
    proportionally rescale the aggregate once for transaction-level refunds.
    """
    if tx.tx_type != TxType.EXPENSE:
        raise ValueError(f"transaction {tx.tx_id!r} must be an EXPENSE")
    participant_ids = list(participants)
    if not participant_ids or any(
        not isinstance(participant_id, str) or not participant_id
        for participant_id in participant_ids
    ):
        raise ValueError("participants must contain non-empty participant IDs")
    if len(set(participant_ids)) != len(participant_ids):
        raise ValueError("participant IDs must be unique")
    participant_set = set(participant_ids)

    _validate_amount(tx.gross_amount, f"gross_amount[{tx.tx_id!r}]")
    _validate_amount(tx.discount_amount, f"discount_amount[{tx.tx_id!r}]")
    if tx.discount_amount > tx.gross_amount:
        raise ValueError(
            f"discount for expense {tx.tx_id!r} exceeds gross_amount"
        )
    if not tx.line_items:
        raise ValueError(f"expense {tx.tx_id!r} must contain line items")

    gross_shares = {participant_id: 0 for participant_id in participant_ids}
    line_item_total = 0
    for item in sorted(tx.line_items, key=lambda line_item: line_item.item_id):
        _validate_amount(item.amount, f"amount[{item.item_id!r}]")
        if not item.weights_map:
            raise ValueError(f"line item {item.item_id!r} has no weights")
        if any(
            participant_id not in participant_set
            for participant_id in item.weights_map
        ):
            raise ValueError(
                f"line item {item.item_id!r} refers to an unknown participant"
            )
        item_shares = allocate_with_largest_remainder(
            item.amount, item.weights_map
        )
        for participant_id, amount in item_shares.items():
            gross_shares[participant_id] += amount
        line_item_total += item.amount

    if line_item_total != tx.gross_amount:
        raise ValueError(
            f"line items for expense {tx.tx_id!r} total "
            f"{line_item_total}, expected {tx.gross_amount}"
        )

    total_refund = 0
    for refund in refunds_for_tx:
        if refund.tx_type != TxType.REFUND or refund.parent_tx_id != tx.tx_id:
            raise ValueError(
                f"refund {refund.tx_id!r} does not reference expense {tx.tx_id!r}"
            )
        _validate_amount(refund.gross_amount, f"gross_amount[{refund.tx_id!r}]")
        if refund.gross_amount <= 0:
            raise ValueError(f"refund {refund.tx_id!r} must have a positive amount")
        total_refund += refund.gross_amount

    effective_paid = tx.gross_amount - tx.discount_amount
    if total_refund > effective_paid:
        raise ValueError(
            f"refund total for expense {tx.tx_id!r} exceeds effective paid"
        )
    if total_refund:
        gross_shares = allocate_with_largest_remainder(
            tx.gross_amount - total_refund, gross_shares
        )
    return {
        participant_id: gross_shares[participant_id]
        for participant_id in sorted(participant_ids)
    }


def allocate_discount(
    gross_shares: dict[str, int],
    discount_amount: int,
    discount_rule: DiscountRule,
) -> dict[str, int]:
    """Allocate a bill-level discount across participants with non-zero gross shares.

    Equal discounts that would make any participant's net share negative are invalid.
    """
    _validate_amount(discount_amount, "discount_amount")
    for participant_id, gross_share in gross_shares.items():
        if not isinstance(participant_id, str) or not participant_id:
            raise ValueError("participant IDs in gross_shares must be non-empty strings")
        _validate_amount(gross_share, f"gross_share[{participant_id!r}]")

    if discount_amount > sum(gross_shares.values()):
        raise ValueError("discount_amount cannot exceed the total gross share")
    if discount_amount == 0:
        return {participant_id: 0 for participant_id in sorted(gross_shares)}

    if discount_rule == DiscountRule.PROPORTIONAL:
        discount_shares = allocate_with_largest_remainder(
            discount_amount, gross_shares
        )
    elif discount_rule == DiscountRule.EQUAL:
        eligible = {
            participant_id: 1
            for participant_id, gross_share in gross_shares.items()
            if gross_share > 0
        }
        allocated = allocate_with_largest_remainder(discount_amount, eligible)
        discount_shares = {
            participant_id: allocated.get(participant_id, 0)
            for participant_id in sorted(gross_shares)
        }
    else:
        raise ValueError(f"unsupported discount rule: {discount_rule!r}")

    for participant_id, gross_share in sorted(gross_shares.items()):
        discount_share = discount_shares[participant_id]
        if discount_share > gross_share:
            raise ValueError(
                "discount allocation cannot exceed a participant's gross share "
                f"({participant_id}: {discount_share} > {gross_share})"
            )
    return discount_shares


def compute_allocations(ledger: TripLedger) -> list[Allocation]:
    """Compute per-transaction, per-participant Allocations for all EXPENSE transactions.

    Refunds reduce gross shares proportionally before discount allocation.
    """
    participant_ids = ledger.active_participant_ids()
    if not participant_ids:
        raise ValueError("ledger must contain at least one active participant")
    if len(set(participant_ids)) != len(participant_ids):
        raise ValueError("active participant IDs must be unique")
    participant_set = set(participant_ids)

    transactions_by_id = {}
    expenses = {}
    refunds_by_expense: dict[str, list] = {}
    for tx in ledger.transactions:
        if not tx.tx_id or tx.tx_id in transactions_by_id:
            raise ValueError(f"transaction ID must be non-empty and unique: {tx.tx_id!r}")
        transactions_by_id[tx.tx_id] = tx
        if (
            tx.status.value != "VALID"
            or not isinstance(tx.proof_ref, str)
            or not tx.proof_ref.strip()
            or tx.proof_ref.strip().lower() in {"none", "null"}
        ):
            raise ValueError(
                f"transaction {tx.tx_id!r} is not valid or has no proof_ref"
            )
        _validate_amount(tx.gross_amount, f"gross_amount[{tx.tx_id!r}]")

        if tx.tx_type.value == "EXPENSE":
            _validate_amount(tx.discount_amount, f"discount_amount[{tx.tx_id!r}]")
            if tx.discount_amount > tx.gross_amount:
                raise ValueError(
                    f"discount for expense {tx.tx_id!r} exceeds gross_amount"
                )
            if tx.payer_id not in participant_set:
                raise ValueError(f"expense {tx.tx_id!r} has an unknown payer")
            if not tx.line_items:
                raise ValueError(f"expense {tx.tx_id!r} must contain line items")
            line_item_total = 0
            for item in tx.line_items:
                _validate_amount(item.amount, f"amount[{item.item_id!r}]")
                if not item.weights_map:
                    raise ValueError(f"line item {item.item_id!r} has no weights")
                if any(pid not in participant_set for pid in item.weights_map):
                    raise ValueError(
                        f"line item {item.item_id!r} refers to an unknown participant"
                    )
                line_item_total += item.amount
            if line_item_total != tx.gross_amount:
                raise ValueError(
                    f"line items for expense {tx.tx_id!r} total "
                    f"{line_item_total}, expected {tx.gross_amount}"
                )
            expenses[tx.tx_id] = tx
        elif tx.tx_type.value == "REFUND":
            if tx.gross_amount <= 0:
                raise ValueError(f"refund {tx.tx_id!r} must have a positive amount")
            if tx.discount_amount != 0:
                raise ValueError(f"refund {tx.tx_id!r} cannot have a discount")
            if tx.refund_recipient_id not in participant_set:
                raise ValueError(f"refund {tx.tx_id!r} has an unknown recipient")
            if not tx.parent_tx_id:
                raise ValueError(f"refund {tx.tx_id!r} must reference a parent expense")
            refunds_by_expense.setdefault(tx.parent_tx_id, []).append(tx)
        else:
            raise ValueError(f"unsupported transaction type: {tx.tx_type!r}")

    for parent_tx_id, refunds in refunds_by_expense.items():
        parent = expenses.get(parent_tx_id)
        if parent is None:
            raise ValueError(
                f"refund {refunds[0].tx_id!r} references a missing or non-expense "
                f"transaction {parent_tx_id!r}"
            )

    allocations: list[Allocation] = []
    for tx in ledger.transactions:
        if tx.tx_type.value != "EXPENSE":
            continue

        gross_shares = compute_tx_gross_shares(
            tx,
            refunds_by_expense.get(tx.tx_id, []),
            participant_ids,
        )

        try:
            discount_shares = allocate_discount(
                gross_shares, tx.discount_amount, tx.discount_rule
            )
        except ValueError as exc:
            raise ValueError(f"expense {tx.tx_id!r}: {exc}") from exc
        for participant_id in sorted(participant_ids):
            gross_share = gross_shares[participant_id]
            discount_share = discount_shares[participant_id]
            allocations.append(
                Allocation(
                    tx_id=tx.tx_id,
                    participant_id=participant_id,
                    gross_share=gross_share,
                    discount_share=discount_share,
                    net_share=gross_share - discount_share,
                )
            )
    return allocations


def compute_net_balances(ledger: TripLedger) -> dict[str, int]:
    """Compute NetBalance[p] = Paid[p] - RefundReceived[p] - FairShare[p] for all active participants.

    Invalid transaction data raises ValueError rather than returning an unbalanced result.
    """
    participant_ids = ledger.active_participant_ids()
    allocations = compute_allocations(ledger)
    paid = {participant_id: 0 for participant_id in participant_ids}
    refund_received = {participant_id: 0 for participant_id in participant_ids}
    fair_share = {participant_id: 0 for participant_id in participant_ids}

    for tx in ledger.transactions:
        if tx.tx_type.value == "EXPENSE":
            paid[tx.payer_id] += tx.gross_amount - tx.discount_amount
        else:
            refund_received[tx.refund_recipient_id] += tx.gross_amount

    for allocation in allocations:
        fair_share[allocation.participant_id] += allocation.net_share

    net_balances = {
        participant_id: (
            paid[participant_id]
            - refund_received[participant_id]
            - fair_share[participant_id]
        )
        for participant_id in participant_ids
    }
    if sum(net_balances.values()) != 0:
        raise ValueError("settlement invariant failed: net balances do not sum to zero")
    return net_balances


def simplify_debts(net_balances: dict[str, int]) -> list[Transfer]:
    """Match largest debts and credits first, with deterministic ID tie-breaking."""
    if not isinstance(net_balances, Mapping):
        raise TypeError("net_balances must be a mapping")
    for participant_id, balance in net_balances.items():
        if not isinstance(participant_id, str) or not participant_id:
            raise ValueError("participant IDs must be non-empty strings")
        if isinstance(balance, bool) or not isinstance(balance, int):
            raise TypeError(f"net balance for {participant_id!r} must be an integer")
    if sum(net_balances.values()) != 0:
        raise ValueError("net balances must sum to zero before debt simplification")

    creditors = [
        (-balance, participant_id)
        for participant_id, balance in net_balances.items()
        if balance > 0
    ]
    debtors = [
        (-abs(balance), participant_id)
        for participant_id, balance in net_balances.items()
        if balance < 0
    ]
    heapq.heapify(creditors)
    heapq.heapify(debtors)

    transfers: list[Transfer] = []
    while creditors and debtors:
        negative_credit, creditor_id = heapq.heappop(creditors)
        negative_debt, debtor_id = heapq.heappop(debtors)
        payment = min(-negative_credit, -negative_debt)
        transfers.append(
            Transfer(
                from_participant=debtor_id,
                to_participant=creditor_id,
                amount=payment,
            )
        )

        remaining_credit = -negative_credit - payment
        remaining_debt = -negative_debt - payment
        if remaining_credit:
            heapq.heappush(creditors, (-remaining_credit, creditor_id))
        if remaining_debt:
            heapq.heappush(debtors, (-remaining_debt, debtor_id))

    if creditors or debtors:
        raise ArithmeticError("debt simplification left unmatched balances")
    non_zero_count = sum(balance != 0 for balance in net_balances.values())
    if len(transfers) > max(0, non_zero_count - 1):
        raise ArithmeticError("debt simplification exceeded the N - 1 transfer bound")
    return transfers
