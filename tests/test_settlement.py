"""M03 - Đậu Cao Dũng (25127301): kiểm thử theo Frozen Contract.
Các hàm TODO chưa triển khai được ghi nhận SKIPPED, không tính là PASS.
"""
from pathlib import Path
import pytest
from src.models import DiscountRule, TxStatus, load_ledger_from_json
from src.settlement_engine import (allocate_with_largest_remainder, allocate_discount,
    compute_allocations, compute_net_balances, simplify_debts)
from src.validator import validate_ledger

SAMPLE_PATH = Path(__file__).resolve().parents[1] / 'data' / 'sample_trip.json'

@pytest.fixture
def ledger():
    return load_ledger_from_json(SAMPLE_PATH)


def run_implemented(fn, *args):
    # Chỉ bỏ qua TODO được đánh dấu rõ trong scaffold, không che lỗi khác
    try:
        return fn(*args)
    except NotImplementedError as exc:
        if str(exc).startswith(('TODO(M06 - Huy):', 'TODO(M04 - Khang):')):
            pytest.skip(f'Chờ triển khai {fn.__name__}: {exc}')
        raise


def check_transfers(balances, transfers):
    remaining = balances.copy()
    active = sum(v != 0 for v in balances.values())
    assert len(transfers) <= max(0, active - 1)
    for t in transfers:
        assert type(t.amount) is int and t.amount > 0
        assert balances[t.from_participant] < 0 < balances[t.to_participant]
        assert t.amount <= min(-remaining[t.from_participant], remaining[t.to_participant])
        remaining[t.from_participant] += t.amount
        remaining[t.to_participant] -= t.amount
    assert all(v == 0 for v in remaining.values())


def test_topic9_canonical_scenario_proportional(ledger):
    balances = run_implemented(compute_net_balances, ledger)
    assert balances == {'An': 493000, 'Binh': -603000, 'Chi': 110000}
    assert sum(balances.values()) == 0


def test_topic9_equal_discount_variant(ledger):
    ledger.transactions[2].discount_rule = DiscountRule.EQUAL
    assert run_implemented(compute_net_balances, ledger) == {'An': 490000, 'Binh': -600000, 'Chi': 110000}


def test_payer_is_also_diner(ledger):
    for item in ledger.transactions[2].line_items:
        if 'An' in item.weights_map:
            item.weights_map['Chi'] = item.weights_map.pop('An')
    assert run_implemented(compute_net_balances, ledger) == {'An': 700000, 'Binh': -603000, 'Chi': -97000}


def test_cross_recipient_refund(ledger):
    ledger.transactions.pop()
    assert run_implemented(compute_net_balances, ledger) == {'An': 700000, 'Binh': -450000, 'Chi': -250000}


def test_allocation_totals(ledger):
    rows = run_implemented(compute_allocations, ledger)
    assert sum(r.net_share for r in rows if r.tx_id == 'TX01') == 1000000
    assert sum(r.net_share for r in rows if r.tx_id == 'TX03') == 360000
    assert sum(r.net_share for r in rows if r.tx_id == 'TX03' and r.participant_id == 'Chi') == 0
    assert all(type(r.net_share) is int and r.net_share >= 0 for r in rows)


@pytest.mark.parametrize('amount,weights,expected', [
    (100, {'C':1,'B':1,'A':1}, {'A':34,'B':33,'C':33}),
    (1, {'A':0,'B':1}, {'A':0,'B':1}),
    (0, {'A':1,'B':2}, {'A':0,'B':0}),
    (1000000, {'An':2,'Binh':1,'Chi':1}, {'An':500000,'Binh':250000,'Chi':250000}),
])
def test_largest_remainder(amount, weights, expected):
    result = run_implemented(allocate_with_largest_remainder, amount, weights)
    assert result == expected
    assert sum(result.values()) == amount
    assert all(type(v) is int for v in result.values())


@pytest.mark.parametrize('rule,expected', [
    (DiscountRule.PROPORTIONAL, {'An':23000,'Binh':17000}),
    (DiscountRule.EQUAL, {'An':20000,'Binh':20000}),
])
def test_discount(rule, expected):
    result = run_implemented(allocate_discount, {'An':230000,'Binh':170000,'Chi':0},40000,rule)
    assert {k:v for k,v in result.items() if v} == expected
    assert sum(result.values()) == 40000


@pytest.mark.parametrize('balances', [
    {'An':493000,'Binh':-603000,'Chi':110000},
    {'A':0,'B':0},
    {'A':100,'B':-50,'C':-50,'D':0},
])
def test_debt_settlement(balances):
    check_transfers(balances, run_implemented(simplify_debts, balances.copy()))


def test_valid_sample(ledger):
    assert run_implemented(validate_ledger, ledger) == []


@pytest.mark.parametrize('case', ['missing_proof','clarification','wrong_total','negative_weight',
    'empty_weights','unknown_payer','excess_refund','unknown_parent','duplicate_tx'])
def test_invalid_ledger(ledger, case):
    room, refund, dinner = ledger.transactions
    if case == 'missing_proof': room.proof_ref = ''
    elif case == 'clarification': room.status = TxStatus.NEEDS_CLARIFICATION
    elif case == 'wrong_total': room.line_items[0].amount -= 1
    elif case == 'negative_weight': room.line_items[0].weights_map['An'] = -1
    elif case == 'empty_weights': room.line_items[0].weights_map = {}
    elif case == 'unknown_payer': room.payer_id = 'Unknown'
    elif case == 'excess_refund': refund.gross_amount = 1200001
    elif case == 'unknown_parent': refund.parent_tx_id = 'Missing'
    elif case == 'duplicate_tx': dinner.tx_id = room.tx_id
    issues = run_implemented(validate_ledger, ledger)
    assert issues, f'Validator must flag {case}'
    assert any(issue.severity in ('ERROR','NEEDS_CLARIFICATION') for issue in issues)

# M03: ca kiểm thử bổ sung theo review PR #5

def test_m03_qa04_refund_and_discount_same_bill(ledger):
    room = ledger.transactions[0]
    room.discount_amount = 100000
    assert validate_ledger(ledger) == []
    rows = [r for r in compute_allocations(ledger) if r.tx_id == room.tx_id]
    assert {r.participant_id: r.net_share for r in rows} == {
        'An': 450000, 'Binh': 225000, 'Chi': 225000}
    balances = compute_net_balances(ledger)
    assert balances == {'An': 443000, 'Binh': -578000, 'Chi': 135000}
    assert sum(balances.values()) == 0


def test_m03_qa05_equal_discount_exceeds_gross_share(ledger):
    dinner = ledger.transactions[2]
    dinner.discount_rule = DiscountRule.EQUAL
    dinner.discount_amount = 360000
    issues = validate_ledger(ledger)
    assert any(i.tx_id == dinner.tx_id and i.severity == 'ERROR' for i in issues)


def test_m03_simplify_debts_rejects_nonzero_total():
    with pytest.raises(ValueError):
        simplify_debts({'An': 100, 'Binh': -90})
