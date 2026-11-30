"""分成池计算（Payout）：按挣得型荣誉币的衰减权重分配池子。

规则（docs/PROJECT_FRAMEWORK.md §6.4 / §10.1）：
- 权重 = 挣得币 × 0.5^(账龄月数 / 半衰期)，默认半衰期 12 个月；
- 分成按**衰减后权重占比**分配；15% 单账号上限只约束投票权重，不约束分成
  （否则唯一持有人只能分到 15%，池子永远发不完）；
- 整数工分、最大余数法分配，合计精确等于池子（守恒）。

本模块只做计算，不碰真实资金。真实支付（P1）= 本计算 + 人工审批 + 持牌通道打款。
"""
import datetime as dt
from typing import Dict, List, Tuple

Entry = Dict
Row = Tuple[Entry, float, float, int]  # (entry, 账龄月, 衰减权重, 分配工分)

DAYS_PER_MONTH = 30.44


def months_between(d1: dt.date, d2: dt.date) -> float:
    return max(0.0, (d2 - d1).days / DAYS_PER_MONTH)


def weights(entries: List[Entry], as_of: dt.date, half_life_months: float = 12.0) -> List[Tuple[Entry, float, float]]:
    out = []
    for e in entries:
        minted = dt.date.fromisoformat(str(e.get("date", as_of.isoformat())))
        age = months_between(minted, as_of)
        w = float(e["amount"]) * (0.5 ** (age / half_life_months))
        out.append((e, age, w))
    return out


def allocate(weighted: List[Tuple[Entry, float, float]], pool_gongfen: int) -> List[Row]:
    """整数工分分配（最大余数法）：合计精确等于 pool_gongfen。"""
    total = sum(w for _, _, w in weighted)
    if total <= 0 or pool_gongfen <= 0:
        return [(e, age, w, 0) for e, age, w in weighted]

    exact = [(e, age, w, w * pool_gongfen / total) for e, age, w in weighted]
    rows = [(e, age, w, int(x)) for e, age, w, x in exact]
    leftover = pool_gongfen - sum(a for *_, a in rows)
    order = sorted(range(len(exact)), key=lambda i: exact[i][3] - int(exact[i][3]), reverse=True)
    for k in range(leftover):
        i = order[k % len(order)]
        e, age, w, a = rows[i]
        rows[i] = (e, age, w, a + 1)
    return rows
