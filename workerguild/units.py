"""货币单位：工分（账本最小整数单位）与工人币的换算。

1 工人币 = 10^6 工分。法币锚定汇率（「一毛钱 ≈ 几千亿工人币」量级）上线前冻结，
见 docs/PROJECT_FRAMEWORK.md §6.1。账本一律用整数工分，禁用浮点。
"""

GONGFEN_PER_COIN = 10**6


def fmt(gongfen: int) -> str:
    """工分 -> 可读的工人币字符串。"""
    return f"{gongfen / GONGFEN_PER_COIN:.2f} 工人币"


def coins_to_gongfen(coins: float) -> int:
    """工人币 -> 工分（四舍五入取整）。"""
    return int(round(coins * GONGFEN_PER_COIN))
