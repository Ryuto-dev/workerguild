"""端到端演示：一条命令走完主线（托管 -> 派单 -> 执行 -> 验收 -> 结算/退款）。

运行：python scripts/demo.py
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workerguild import units
from workerguild.cli import utf8_console
from workerguild.pipeline import Market

utf8_console()  # 控制台输出固定 UTF-8：cp1252 的 Windows 上打印中文不再崩溃

MESSY = """# WorkerGuild 演示文档  
##  介绍
这是一个格式混乱的 Markdown：标题前没有空行，行尾有空白，列表符号混用。  
* 星号列表项
+ 加号列表项
##  结尾
感谢阅读。"""


def banner(title):
    print(f"\n{'=' * 62}\n{title}\n{'=' * 62}")


def main():
    state = Path(__file__).resolve().parent.parent / "state" / "demo"
    if state.exists():
        shutil.rmtree(state)  # 每次全新演示
    m = Market(data_dir=str(state))

    banner("0/ 模拟期充值：buyer_demo 充值 100 工人币")
    m.ledger.fund("buyer_demo", units.coins_to_gongfen(100))
    print(f"余额: {units.fmt(m.ledger.balance('buyer_demo'))}")

    banner("1/ 自动派单：谁便宜且靠谱就给谁（Router v0 规则排序）")
    t1 = m.submit(goal="统计这份文档", content=MESSY, task_tags=["stats"])
    print(f"任务 {t1.task_id} -> 工人 [{t1.worker_id}]  预算 {units.fmt(t1.budget_gongfen)}")
    print(f"状态: {t1.state}")
    print(f"产出: {t1.result.get('output')}")

    banner("2/ 指名派单：md-clean 清理格式")
    t2 = m.submit(goal="清理格式", content=MESSY, worker_id="md-clean")
    print(f"状态: {t2.state}   验收: {t2.verify_report}")
    print("---- 清理后的文档 ----")
    print(t2.result["output"]["content"])

    banner("3/ 目录生成")
    t3 = m.submit(goal="生成目录", content=MESSY, worker_id="toc-generator")
    print(f"状态: {t3.state}   目录条目: {t3.result['output'] and t3.result.get('metrics', {}).get('toc_items')}")
    print(t3.result["output"]["content"][:400] + "\n...")

    banner("4/ 失败即退款：doc-translate 未配置 LLM Key（预期走退款路径）")
    import os

    t4 = m.submit(goal="翻译", content="你好，世界。这是一个翻译演示。", worker_id="doc-translate")
    print(f"状态: {t4.state}")
    print(f"原因: {t4.result.get('error')}")
    print(f"买家余额（应仍为扣除前 3 单后的余额）: {units.fmt(m.ledger.balance('buyer_demo'))}")

    banner("5/ 账本与统计")
    print("账户余额:")
    for acc in ("buyer_demo", "author:founder", "escrow", "platform"):
        print(f"  {acc:16s} {units.fmt(m.ledger.balance(acc))}")
    total = m.ledger.total_gongfen()
    print(f"守恒校验 SUM(all) = {total} （恒为 0：mint 为负，无凭空增发）")
    print("工人统计:")
    for wid, s in sorted(m.get_stats().items()):
        rate = s["success"] / s["runs"] if s["runs"] else 0
        print(f"  {wid:22s} runs={s['runs']} success={s['success']} ({rate:.0%}) avg={s['total_latency_s'] / s['runs']:.2f}s")
    assert total == 0, "账本不守恒！"

    banner("6/ 治理：荣誉币创世（创始人 1%）")
    print("见 governance/honor_ledger.yaml —— founder:xiaofango 10,000 / 1,000,000（1%）")
    print("其余 99% 只能通过公开贡献计分规则铸造。速览: docs/COINS.md")

    banner("启动 Web 表单：uvicorn server.app:app --reload -> http://127.0.0.1:8000")


if __name__ == "__main__":
    main()
