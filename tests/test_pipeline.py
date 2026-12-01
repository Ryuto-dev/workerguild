from workerguild import units
from workerguild.pipeline import Market

MESSY = """# Demo  
##  intro
hello world  
* item one
+ item two
## outro
"""


def mk(tmp_path):
    m = Market(data_dir=str(tmp_path / "state"))
    m.ledger.fund("buyer_demo", units.coins_to_gongfen(100))
    return m


def test_e2e_settled(tmp_path):
    m = mk(tmp_path)
    t = m.submit(goal="clean my markdown", content=MESSY, worker_id="md-clean")
    assert t.state == "SETTLED"
    assert t.verify_report["passed"]
    out = t.result["output"]["content"]
    assert "* item" not in out and "+ item" not in out
    assert "Demo  " not in out  # 行尾空白已去除
    assert m.ledger.balance("author:founder") == t.budget_gongfen
    assert m.ledger.total_gongfen() == 0


def test_e2e_refund_on_worker_failure(tmp_path):
    m = mk(tmp_path)
    before = m.ledger.balance("buyer_demo")
    t = m.submit(goal="translate", content="你好，世界", worker_id="doc-translate")
    assert t.state == "REFUNDED"  # 未配置 GUILD_LLM_API_KEY -> 失败 -> 退款
    assert m.ledger.balance("buyer_demo") == before
    stats = m.get_stats()["doc-translate"]
    assert stats["runs"] == 1 and stats["success"] == 0
    assert m.ledger.total_gongfen() == 0


def test_auto_routing_by_tags(tmp_path):
    m = mk(tmp_path)
    t = m.submit(goal="stats please", content=MESSY, task_tags=["stats"])
    assert t.worker_id == "doc-stats"
    assert t.state == "SETTLED"


def test_frontmatter_worker(tmp_path):
    m = mk(tmp_path)
    t = m.submit(goal="add frontmatter", content="# 我的标题\n\n正文", worker_id="frontmatter-normalize")
    assert t.state == "SETTLED"
    assert t.result["output"]["content"].startswith("---\n")
    assert "title: 我的标题" in t.result["output"]["content"]


def test_list_tasks_includes_buyer(tmp_path):
    m = mk(tmp_path)
    m.submit(goal="who", content="# A\n\n## B\n", worker_id="toc-generator")
    rows = m.list_tasks(buyer="buyer_demo")
    assert rows and rows[0]["buyer"] == "buyer_demo"
    assert m.list_tasks(buyer="ghost-user") == []


def test_toc_worker(tmp_path):
    m = mk(tmp_path)
    t = m.submit(goal="make toc", content="# T\n\n## A\n\n### B\n", worker_id="toc-generator")
    assert t.state == "SETTLED"
    assert "## 目录" in t.result["output"]["content"]
    assert "[A](#a)" in t.result["output"]["content"]


def test_unexpected_error_after_escrow_refunds_buyer(tmp_path, monkeypatch):
    """托管之后的意外异常必须落到退款，买方的钱不能停在托管账户里。"""
    import workerguild.pipeline as pipeline_mod

    def boom(spec, payload, timeout_s=None):
        raise RuntimeError("simulated failure after escrow")

    monkeypatch.setattr(pipeline_mod, "run_worker", boom)
    m = mk(tmp_path)
    before = m.ledger.balance("buyer_demo")
    t = m.submit(goal="x", content="# A\n\n## B\n", worker_id="md-clean")
    assert t.state == "REFUNDED"
    assert t.verify_report["results"][0]["id"] == "internal_error"
    assert m.ledger.balance("buyer_demo") == before
    assert m.ledger.balance("escrow") == 0
    assert m.ledger.total_gongfen() == 0


def test_task_content_is_utf8_regardless_of_console_encoding(tmp_path, monkeypatch):
    """模拟西欧 Windows 控制台（cp1252）：含中文的任务照常结算，而不是编码失败。"""
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    m = mk(tmp_path)
    text = "# 标题\n\n## 小节\n\nПривет мир — déjà vu\n"
    t = m.submit(goal="clean", content=text, worker_id="md-clean")
    assert t.state == "SETTLED"
    assert "Привет мир — déjà vu" in t.result["output"]["content"]
