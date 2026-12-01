"""分成池计算 CLI：读荣誉账本 -> 算每个人的份额（只算不发）。

用法：
    python scripts/calc_payout.py --pool 1000                # 1000 工人币的池子
    python scripts/calc_payout.py --pool-gongfen 1000000000 --as-of 2027-05-30
"""
import argparse
import datetime as dt
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workerguild.cli import utf8_console
from workerguild.payout import allocate, weights
from workerguild.units import GONGFEN_PER_COIN, fmt

utf8_console()  # 控制台输出固定 UTF-8：cp1252 的 Windows 上打印中文不再崩溃

DEFAULT_LEDGER = Path(__file__).resolve().parent.parent / "governance" / "honor_ledger.yaml"


def main():
    ap = argparse.ArgumentParser(description="按荣誉账本计算分成池分配（只算不发；真实支付=本计算+人工审批+持牌通道）")
    ap.add_argument("--pool", type=float, default=0.0, help="池子金额（工人币）")
    ap.add_argument("--pool-gongfen", type=int, default=0, help="池子金额（工分，优先于 --pool）")
    ap.add_argument("--as-of", default=dt.date.today().isoformat())
    ap.add_argument("--half-life-months", type=float, default=12.0, help="票权/分成权重半衰期（默认 12 个月）")
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    args = ap.parse_args()

    pool = args.pool_gongfen or int(round(args.pool * GONGFEN_PER_COIN))
    if pool <= 0:
        sys.exit("请用 --pool <工人币> 或 --pool-gongfen <工分> 指定分成池")

    data = yaml.safe_load(Path(args.ledger).read_text(encoding="utf-8"))
    entries = list(data.get("entries", []))
    as_of = dt.date.fromisoformat(args.as_of)

    rows = allocate(weights(entries, as_of, args.half_life_months), pool)
    total_w = sum(r[2] for r in rows)

    print(f"分成池: {fmt(pool)} | 账本: {args.ledger} | 截至: {as_of} | 半衰期: {args.half_life_months} 个月")
    print(f"{'holder':<26}{'amount':>10}{'age(mo)':>9}{'weight':>12}{'share':>8}{'payout':>18}")
    for e, age, w, a in rows:
        share = (w / total_w * 100) if total_w else 0.0
        print(f"{e['holder']:<26}{e['amount']:>10}{age:>9.1f}{w:>12.1f}{share:>7.1f}%{fmt(a):>18}")
    check = sum(a for *_, a in rows)
    print(f"合计: {fmt(check)} | 守恒校验: {'OK' if check == pool else 'ERROR'}")


if __name__ == "__main__":
    main()
