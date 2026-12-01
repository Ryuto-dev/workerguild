"""主线编排：发布 -> 托管 -> 派单 -> 执行 -> 确定性验收 -> 结算/退款 -> 统计。

这就是框架 §13.2 的 v1 主线——一条链路，先跑通再加固。
"""
import json
import sqlite3
import threading
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from .ledger import Ledger
from .models import Task, VerifyRule, WorkerSpec
from .router import Registry, rank
from .runner import run_worker
from .verify import VerifyEngine


class Market:
    def __init__(self, data_dir: str = "state", workers_dir: Optional[str] = None):
        root = Path(__file__).resolve().parent.parent
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.workers_dir = Path(workers_dir) if workers_dir else root / "workers"

        self.ledger = Ledger(self.data_dir / "ledger.sqlite")
        # 献纳的工人落在 <data_dir>/uploads/workers/（git 忽略），仓库的 workers/ 目录只放内置工人
        self.uploads_dir = self.data_dir / "uploads" / "workers"
        self.registry = Registry(self.workers_dir, extra_dirs=[self.uploads_dir])
        self.verify_engine = VerifyEngine()
        self._lock = threading.Lock()

        self.stats_conn = sqlite3.connect(str(self.data_dir / "stats.sqlite"), check_same_thread=False)
        self.stats_conn.execute(
            "CREATE TABLE IF NOT EXISTS worker_stats("
            "worker_id TEXT PRIMARY KEY, runs INTEGER DEFAULT 0, success INTEGER DEFAULT 0, total_latency_s REAL DEFAULT 0)"
        )
        self.stats_conn.commit()

        self.tasks_conn = sqlite3.connect(str(self.data_dir / "tasks.sqlite"), check_same_thread=False)
        self.tasks_conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks("
            "task_id TEXT PRIMARY KEY, ts REAL, state TEXT, worker_id TEXT, goal TEXT, budget INTEGER, "
            "result TEXT, verify TEXT, buyer TEXT)"
        )
        try:  # 兼容旧库（v0.2.x 之前的 state 目录没有 buyer 列）
            self.tasks_conn.execute("ALTER TABLE tasks ADD COLUMN buyer TEXT")
        except sqlite3.OperationalError:
            pass
        self.tasks_conn.commit()

    # ---- 统计 ---------------------------------------------------------------
    def get_stats(self) -> Dict[str, Dict[str, float]]:
        rows = self.stats_conn.execute("SELECT worker_id, runs, success, total_latency_s FROM worker_stats").fetchall()
        return {r[0]: {"runs": r[1], "success": r[2], "total_latency_s": r[3]} for r in rows}

    def _bump(self, worker_id: str, success: bool, latency: float) -> None:
        with self._lock:
            self.stats_conn.execute(
                "INSERT INTO worker_stats(worker_id, runs, success, total_latency_s) VALUES(?,1,?,?) "
                "ON CONFLICT(worker_id) DO UPDATE SET runs=runs+1, success=success+?, total_latency_s=total_latency_s+?",
                (worker_id, int(success), latency, int(success), latency),
            )
            self.stats_conn.commit()

    # ---- 持久化 -------------------------------------------------------------
    def _save_task(self, t: Task, buyer: str = "buyer_demo") -> None:
        with self._lock:
            self.tasks_conn.execute(
                "INSERT OR REPLACE INTO tasks VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    t.task_id,
                    time.time(),
                    t.state,
                    t.worker_id,
                    t.goal,
                    t.budget_gongfen,
                    json.dumps(t.result, ensure_ascii=False),
                    json.dumps(t.verify_report, ensure_ascii=False),
                    buyer,
                ),
            )
            self.tasks_conn.commit()

    def list_tasks(self, buyer: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        q = "SELECT task_id, ts, state, worker_id, goal, budget, verify, buyer FROM tasks"
        args: tuple = ()
        if buyer:
            q += " WHERE buyer=?"
            args = (buyer,)
        q += " ORDER BY ts DESC LIMIT ?"
        args += (limit,)
        rows = self.tasks_conn.execute(q, args).fetchall()
        return [
            {
                "task_id": r[0],
                "ts": r[1],
                "state": r[2],
                "worker_id": r[3],
                "goal": r[4],
                "budget_gongfen": r[5],
                "verify": json.loads(r[6]) if r[6] else None,
                "buyer": r[7],
            }
            for r in rows
        ]

    def _verify(self, chosen: WorkerSpec, task: Task, result: Dict[str, Any]) -> Dict[str, Any]:
        """验收：工人失败直接判不通过；成功则跑它的确定性验收包。"""
        if not result.get("ok"):
            return {
                "passed": False,
                "results": [{"id": "worker_ok", "passed": False, "detail": result.get("error", "工人未成功")}],
                "note": "工人执行失败 -> 托管款全额退回",
            }
        rules = VerifyRule.load(chosen.dir / chosen.verify_file)
        # 产出约定（protocol/verify-spec.md）：文本工人包一层 output.content；结构化工人直接输出对象
        out = result.get("output")
        if isinstance(out, dict) and isinstance(out.get("content"), str):
            output_payload = out["content"]
        else:
            output_payload = out
        return self.verify_engine.run(rules, {"input": task.input, "output_payload": output_payload})

    # ---- 主线 ---------------------------------------------------------------
    def submit(
        self,
        goal: str,
        content: str,
        worker_id: Optional[str] = None,
        buyer: str = "buyer_demo",
        options: Optional[Dict[str, Any]] = None,
        task_tags: Optional[List[str]] = None,
    ) -> Task:
        options = options or {}
        self.registry.maybe_reload()  # 拾取磁盘上的变化（新献纳 / 维护者验收）

        # 1. 派单：指名 or 自动（Router v0）
        if worker_id:
            if worker_id not in self.registry.workers:
                raise ValueError(f"未知工人: {worker_id}")
            chosen: WorkerSpec = self.registry.workers[worker_id]
        else:
            ranked = rank(list(self.registry.workers.values()), self.get_stats(), task_tags)
            if not ranked:
                raise ValueError("没有能接此任务的工人（v0 的降级：转 GitHub Issues 悬赏看板，见框架 §13.3）")
            chosen = ranked[0]

        task = Task(
            task_id=f"T-{time.strftime('%Y%m%d')}-{uuid.uuid4().hex[:6]}",
            goal=goal,
            worker_id=chosen.worker_id,
            input={"content": content, "options": options},
            budget_gongfen=chosen.price_gongfen,
        )

        # 2. 托管：发布即冻结，验收通过才结算
        self.ledger.hold(task.task_id, buyer, task.budget_gongfen)
        task.state = "ESCROWED"
        self._save_task(task, buyer)

        # 3+4. 执行与验收。钱已经托管：这之后的任何意外都必须落到「退款」，绝不停在托管账户里
        task.state = "RUNNING"
        payload = {"task_id": task.task_id, "worker_id": chosen.worker_id, "input": task.input}
        t0 = time.time()
        try:
            result = run_worker(chosen, payload)
            latency = time.time() - t0
            task.result = result
            task.state = "VERIFYING"
            report = self._verify(chosen, task, result)
        except Exception as e:  # noqa: BLE001 — 见上：托管后的异常一律转为失败退款
            latency = time.time() - t0
            report = {
                "passed": False,
                "results": [{"id": "internal_error", "passed": False, "detail": f"{type(e).__name__}: {e}"[:300]}],
                "note": "执行/验收异常 -> 托管款全额退回",
            }
        task.verify_report = report

        # 5. 结算 / 退款 + 统计
        if report["passed"]:
            self.ledger.settle(task.task_id, f"author:{chosen.author}", commission_rate=0.0)
            task.state = "SETTLED"
        else:
            self.ledger.refund(task.task_id, buyer)
            task.state = "REFUNDED"
        self._bump(chosen.worker_id, report["passed"], latency)
        self._save_task(task, buyer)
        return task
