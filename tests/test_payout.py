import datetime as dt

from workerguild.payout import allocate, weights


def test_allocation_conserves_pool():
    entries = [
        {"holder": "a", "amount": 1000, "date": "2026-01-01"},
        {"holder": "b", "amount": 3000, "date": "2026-06-01"},
        {"holder": "c", "amount": 7, "date": "2026-11-01"},
    ]
    rows = allocate(weights(entries, dt.date(2026, 11, 30)), 1_000_000)
    assert sum(r[3] for r in rows) == 1_000_000  # 整数守恒
    # 权重更高者分得更多
    payouts = {r[0]["holder"]: r[3] for r in rows}
    assert payouts["b"] > payouts["a"] > payouts["c"]


def test_decay_reweights_toward_recent_contributors():
    as_of = dt.date(2026, 11, 30)
    old = weights([{"holder": "old", "amount": 1000, "date": "2024-11-30"}], as_of)[0][2]
    new = weights([{"holder": "new", "amount": 1000, "date": "2026-11-30"}], as_of)[0][2]
    assert new == 1000.0
    assert abs(old - 250.0) < 1.0  # 两年 = 两个半衰期 -> 1000 * 0.25


def test_zero_pool_and_empty_ledger():
    assert allocate(weights([], dt.date(2026, 11, 30)), 1_000_000) == []
    rows = allocate(weights([{"holder": "a", "amount": 10, "date": "2026-11-30"}], dt.date(2026, 11, 30)), 0)
    assert all(r[3] == 0 for r in rows)
