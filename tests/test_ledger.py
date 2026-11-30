from workerguild.ledger import Ledger


def mk(tmp_path):
    l = Ledger(tmp_path / "ledger.sqlite")
    l.fund("buyer", 10_000_000)
    return l


def test_settle_with_commission(tmp_path):
    l = mk(tmp_path)
    l.hold("T1", "buyer", 2_000_000)
    l.settle("T1", "author:alice", commission_rate=0.1)
    assert l.balance("buyer") == 8_000_000
    assert l.balance("author:alice") == 1_800_000
    assert l.balance("platform") == 200_000
    assert l.balance("escrow") == 0
    assert l.total_gongfen() == 0  # 守恒：SUM(all) 恒为 0


def test_refund(tmp_path):
    l = mk(tmp_path)
    l.hold("T1", "buyer", 2_000_000)
    l.refund("T1", "buyer")
    assert l.balance("buyer") == 10_000_000
    assert l.total_gongfen() == 0


def test_insufficient_balance(tmp_path):
    l = mk(tmp_path)
    try:
        l.hold("T1", "buyer", 99_000_000)
        assert False, "应当余额不足"
    except Exception:
        pass


def test_double_release_guarded(tmp_path):
    l = mk(tmp_path)
    l.hold("T1", "buyer", 1_000_000)
    l.settle("T1", "author:a")
    try:
        l.refund("T1", "buyer")  # 已结算，不允许再退
        assert False, "不允许重复释放托管"
    except Exception:
        pass


def test_tx_events(tmp_path):
    l = mk(tmp_path)
    l.hold("T1", "buyer", 2_000_000)
    l.settle("T1", "author:alice")
    types = [t["type"] for t in l.txs("T1")]
    assert types == ["hold", "settle"]
