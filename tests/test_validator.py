from dataclasses import replace
from pathlib import Path

import pytest

from src.models import DiscountRule, SplitType, Transaction, TxStatus, load_ledger_from_json
from src.validator import validate_ledger, validate_transaction

SAMPLE_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_trip.json"
PARTICIPANT_IDS = {"An", "Binh", "Chi"}


@pytest.fixture
def ledger():
    return load_ledger_from_json(SAMPLE_PATH)


def test_topic_9_sample_has_no_validation_issues(ledger):
    original = ledger.to_dict()
    room, refund, dinner = ledger.transactions
    assert room.line_items[0].weights_map == {"An": 2, "Binh": 1, "Chi": 1}
    assert (refund.parent_tx_id, refund.refund_recipient_id, refund.gross_amount) == (
        room.tx_id, "Binh", 200_000
    )
    assert dinner.payer_id == "Chi"
    assert {pid for item in dinner.line_items for pid in item.weights_map} == {"An", "Binh"}
    assert validate_ledger(ledger) == []
    assert ledger.to_dict() == original


@pytest.mark.parametrize("row", [0, 1])
@pytest.mark.parametrize("proof", [None, "", " \t\n", "None"])
def test_missing_proof_is_reported_without_mutating_status(ledger, row, proof):
    tx = ledger.transactions[row]
    tx.proof_ref = proof
    issues = validate_ledger(ledger)

    assert [(issue.tx_id, issue.severity) for issue in issues] == [(tx.tx_id, "NEEDS_CLARIFICATION")]
    assert "proof_ref" in issues[0].message
    assert tx.status == TxStatus.VALID


def test_null_proof_read_through_the_frozen_model_is_missing(ledger):
    raw = ledger.transactions[0].to_dict()
    raw["proof_ref"] = None
    tx = Transaction.from_dict(raw)
    assert validate_transaction(tx, PARTICIPANT_IDS)[0].severity == "NEEDS_CLARIFICATION"


def test_explicit_pending_status_requires_record_keeper_confirmation(ledger):
    tx = ledger.transactions[0]
    tx.status = TxStatus.NEEDS_CLARIFICATION
    issues = validate_transaction(tx, PARTICIPANT_IDS)
    assert [issue.severity for issue in issues] == ["NEEDS_CLARIFICATION"]

    tx.status = TxStatus.VALID
    assert validate_transaction(tx, PARTICIPANT_IDS) == []


@pytest.mark.parametrize("total", [399_999, 360_000])
def test_expense_line_items_sum_to_gross_before_discount(ledger, total):
    dinner = ledger.transactions[2]
    dinner.line_items[-1].amount -= dinner.gross_amount - total
    issues = validate_transaction(dinner, PARTICIPANT_IDS)
    assert len(issues) == 1
    assert "line_items" in issues[0].message


@pytest.mark.parametrize(
    "weights", [None, {}, {"An": -1}, {"An": 0}, {"An": True}, {"An": 1.5}, {"Unknown": 1}]
)
def test_invalid_weights_are_reported_against_the_line_item(ledger, weights):
    room = ledger.transactions[0]
    room.line_items[0].weights_map = weights
    issues = validate_transaction(room, PARTICIPANT_IDS)
    assert [(issue.tx_id, issue.severity) for issue in issues] == [(room.tx_id, "ERROR")]
    assert room.line_items[0].item_id in issues[0].message


def test_zero_weight_is_allowed_when_another_weight_is_positive(ledger):
    dinner = ledger.transactions[2]
    for item in dinner.line_items:
        item.weights_map["Chi"] = 0
    assert validate_ledger(ledger) == []


def test_chi_can_also_be_a_diner_with_equal_discount(ledger):
    dinner = ledger.transactions[2]
    dinner.discount_rule = DiscountRule.EQUAL
    for item in dinner.line_items:
        if "An" in item.weights_map:
            item.weights_map["Chi"] = item.weights_map.pop("An")
    assert validate_ledger(ledger) == []


@pytest.mark.parametrize(
    "an_gross, discount, refunds, overallocated",
    [
        (10_000, 30_000, (), "An"),
        (10_000, 20_000, (), None),
        (10_000, 20_001, (), "An"),
        (390_000, 20_001, (), None),
        (10_000, 20_000, (20_000, 20_000), "An"),
        (1, 3, (399_000,), None),
    ],
)
def test_equal_discount_respects_each_diners_gross_share(
    ledger, an_gross, discount, refunds, overallocated
):
    dinner = ledger.transactions[2]
    dinner.line_items[0].amount = an_gross
    dinner.line_items[1].amount = dinner.gross_amount - an_gross
    dinner.line_items.pop()
    dinner.discount_rule = DiscountRule.EQUAL
    dinner.discount_amount = discount
    for number, amount in enumerate(refunds, start=4):
        ledger.transactions.append(
            replace(
                ledger.transactions[1],
                tx_id=f"TX{number:02}",
                parent_tx_id=dinner.tx_id,
                gross_amount=amount,
            )
        )

    issues = validate_ledger(ledger)
    if overallocated is None:
        assert issues == []
    else:
        assert [(issue.tx_id, issue.severity) for issue in issues] == [(dinner.tx_id, "ERROR")]
        assert "EQUAL" in issues[0].message
        assert overallocated in issues[0].message

    if not refunds:
        assert validate_transaction(dinner, PARTICIPANT_IDS) == issues


def test_equal_discount_checks_gross_shares_from_weighted_items(ledger):
    dinner = ledger.transactions[2]
    dinner.discount_rule = DiscountRule.EQUAL
    dinner.discount_amount = 30_000
    dinner.line_items = [
        replace(
            dinner.line_items[0],
            amount=400_000,
            split_type=SplitType.WEIGHTED,
            weights_map={"An": 1, "Binh": 39, "Chi": 0},
        )
    ]

    issues = validate_ledger(ledger)
    assert [(issue.tx_id, issue.severity) for issue in issues] == [(dinner.tx_id, "ERROR")]
    assert "An: giảm giá EQUAL (15000đ) vượt phần gộp (10000đ)" in issues[0].message


def test_equal_discount_after_refund_matches_settlement_allocation(ledger):
    dinner = ledger.transactions[2]
    dinner.gross_amount = 20
    dinner.discount_amount = 6
    dinner.discount_rule = DiscountRule.EQUAL
    dinner.line_items = [
        replace(
            dinner.line_items[0],
            amount=16,
            split_type=SplitType.WEIGHTED,
            weights_map={"An": 5, "Binh": 4, "Chi": 3},
        ),
        replace(
            dinner.line_items[1],
            amount=4,
            split_type=SplitType.WEIGHTED,
            weights_map={"An": 1, "Binh": 3, "Chi": 1},
        ),
    ]
    refund = ledger.transactions[1]
    refund.parent_tx_id = dinner.tx_id
    refund.gross_amount = 14

    assert validate_ledger(ledger) == []


@pytest.mark.parametrize("index, weights", [(0, {"An": 1, "Binh": 1}), (2, {"An": 2, "Binh": 1})])
def test_weights_must_match_the_split_type(ledger, index, weights):
    dinner = ledger.transactions[2]
    item = dinner.line_items[index]
    item.weights_map = weights
    issues = validate_transaction(dinner, PARTICIPANT_IDS)
    assert len(issues) == 1
    assert item.item_id in issues[0].message


@pytest.mark.parametrize(
    "field, value",
    [
        ("payer_id", None),
        ("gross_amount", True),
        ("gross_amount", "400000"),
        ("discount_amount", 400_001),
        ("discount_rule", "UNKNOWN"),
        ("line_items", []),
    ],
)
def test_other_invalid_expense_fields_are_reported(ledger, field, value):
    dinner = ledger.transactions[2]
    setattr(dinner, field, value)
    issues = validate_transaction(dinner, PARTICIPANT_IDS)
    assert len(issues) == 1
    assert field in issues[0].message


@pytest.mark.parametrize("parent_id", [None, "TX02", "NOT-FOUND"])
def test_refund_must_link_to_an_existing_expense(ledger, parent_id):
    refund = ledger.transactions[1]
    refund.parent_tx_id = parent_id
    issues = validate_ledger(ledger)
    assert [(issue.tx_id, issue.severity) for issue in issues] == [(refund.tx_id, "ERROR")]
    assert "parent_tx_id" in issues[0].message


def test_total_refunds_can_equal_but_cannot_exceed_paid_after_discount(ledger):
    room, refund, _ = ledger.transactions
    room.discount_amount = 100_000
    second_refund = replace(refund, tx_id="TX04", gross_amount=900_000)
    ledger.transactions.append(second_refund)
    assert validate_ledger(ledger) == []

    second_refund.gross_amount += 1
    issues = validate_ledger(ledger)
    assert [issue.tx_id for issue in issues] == [refund.tx_id, second_refund.tx_id]
    assert all("vượt số tiền đã trả" in issue.message for issue in issues)


def test_duplicate_transaction_id_makes_refund_link_ambiguous(ledger):
    room, refund, _ = ledger.transactions
    ledger.transactions.append(replace(room))
    issues = validate_ledger(ledger)
    assert [issue.tx_id for issue in issues] == [room.tx_id, refund.tx_id]


def test_duplicate_participant_id_is_reported(ledger):
    ledger.participants.append(replace(ledger.participants[0], active=False))
    issues = validate_ledger(ledger)
    assert len(issues) == 1
    assert "participant_id" in issues[0].message


def test_inactive_participant_cannot_be_a_refund_recipient(ledger):
    ledger.participants[1].active = False
    issues = validate_ledger(ledger)
    assert any(issue.tx_id == "TX02" and "refund_recipient_id" in issue.message for issue in issues)


def test_ledger_requires_an_active_participant(ledger):
    ledger.participants.clear()
    ledger.transactions.clear()
    issues = validate_ledger(ledger)
    assert len(issues) == 1
    assert "thành viên đang tham gia" in issues[0].message
