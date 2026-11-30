"""虚拟账本（模拟期）：SQLite + 64 位整数工分 + 记账事件流。

结算语义（框架 §4.4）：
- fund   : mint -> 账户（模拟期充值）
- hold   : 买方 -> escrow（发布即托管）
- settle : escrow -> 作者（可拆佣金给 platform）
- refund : escrow -> 买方（验收不通过 / 失败 / 超时）

守恒不变量：所有账户余额之和恒为 0（mint 账户为负），任何测试都可用它审计账本。
"""
import sqlite3
import threading
import time
import uuid
from pathlib import Path
from typing import Dict, List, Optional

ESCROW = "escrow"
PLATFORM = "platform"
MINT = "mint"

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
  account_id TEXT PRIMARY KEY,
  balance_gongfen INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS tx (
  tx_id TEXT PRIMARY KEY,
  ts REAL NOT NULL,
  type TEXT NOT NULL,
  task_id TEXT,
  from_acc TEXT NOT NULL,
  to_acc TEXT NOT NULL,
  amount_gongfen INTEGER NOT NULL
);
"""


class LedgerError(Exception):
    pass


class Ledger:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    # ---- 基础查询 -----------------------------------------------------------
    def balance(self, acc: str) -> int:
        row = self.conn.execute("SELECT balance_gongfen FROM accounts WHERE account_id=?", (acc,)).fetchone()
        return row[0] if row else 0

    def total_gongfen(self) -> int:
        """守恒校验：恒为 0。"""
        return self.conn.execute("SELECT COALESCE(SUM(balance_gongfen),0) FROM accounts").fetchone()[0]

    def txs(self, task_id: Optional[str] = None) -> List[Dict]:
        q = "SELECT tx_id, type, task_id, from_acc, to_acc, amount_gongfen FROM tx"
        args: tuple = ()
        if task_id:
            q += " WHERE task_id=?"
            args = (task_id,)
        q += " ORDER BY ts"
        rows = self.conn.execute(q, args).fetchall()
        return [dict(zip(("tx_id", "type", "task_id", "from_acc", "to_acc", "amount"), r)) for r in rows]

    # ---- 结算原语 -----------------------------------------------------------
    def _ensure(self, acc: str) -> None:
        self.conn.execute("INSERT OR IGNORE INTO accounts(account_id) VALUES(?)", (acc,))

    def _move(self, type_: str, frm: str, to: str, amount: int, task_id: Optional[str] = None) -> None:
        if amount < 0:
            raise LedgerError("金额为负")
        if amount == 0:
            return
        with self._lock:
            self._ensure(frm)
            self._ensure(to)
            # mint 是铸币账户，允许为负（守恒校验 SUM(all)==0 依赖这一点；仅模拟期充值使用）
            if frm != MINT and self.balance(frm) < amount:
                raise LedgerError(f"余额不足: {frm} 只有 {self.balance(frm)}，需要 {amount}")
            self.conn.execute("UPDATE accounts SET balance_gongfen=balance_gongfen-? WHERE account_id=?", (amount, frm))
            self.conn.execute("UPDATE accounts SET balance_gongfen=balance_gongfen+? WHERE account_id=?", (amount, to))
            self.conn.execute(
                "INSERT INTO tx VALUES(?,?,?,?,?,?,?)",
                (f"tx-{uuid.uuid4().hex[:12]}", time.time(), type_, task_id, frm, to, amount),
            )
            self.conn.commit()

    def fund(self, acc: str, amount: int) -> None:
        self._move("fund", MINT, acc, amount)

    def hold(self, task_id: str, buyer: str, amount: int) -> None:
        self._move("hold", buyer, ESCROW, amount, task_id)

    def refund(self, task_id: str, buyer: str) -> None:
        self._move("refund", ESCROW, buyer, self._task_flow(task_id), task_id)

    def settle(self, task_id: str, dest: str, commission_rate: float = 0.0) -> None:
        amount = self._task_flow(task_id)
        commission = int(amount * commission_rate)
        self._move("settle", ESCROW, dest, amount - commission, task_id)
        if commission > 0:
            self._move("commission", ESCROW, PLATFORM, commission, task_id)

    def _task_flow(self, task_id: str) -> int:
        rows = self.conn.execute(
            "SELECT type, amount_gongfen FROM tx WHERE task_id=? ORDER BY ts", (task_id,)
        ).fetchall()
        held = sum(a for t, a in rows if t == "hold")
        released = sum(a for t, a in rows if t in ("settle", "refund", "commission"))
        available = held - released
        if available <= 0:
            raise LedgerError("该任务没有在托管的资金")
        return available
