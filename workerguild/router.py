"""Router v0：能力匹配 + 统计平滑排序。

P1 升级为「向量召回 + 性价比评分」（框架 §4.2）；v0 只需确定性可解释的规则。
"""
from pathlib import Path
from typing import Dict, List, Optional

from .models import WorkerSpec


class Registry:
    """扫描 workers/ 目录加载全部 Worker Spec。"""

    def __init__(self, workers_dir: Path):
        self.workers_dir = Path(workers_dir)
        self.workers: Dict[str, WorkerSpec] = {}
        self._scan()

    def _scan(self) -> None:
        self.workers = {}
        for p in sorted(self.workers_dir.glob("*/worker.yaml")):
            spec = WorkerSpec.from_yaml(p)
            self.workers[spec.worker_id] = spec

    def reload(self) -> None:
        """献纳新资产后热加载。"""
        self._scan()


def rank(candidates: List[WorkerSpec], stats: Dict[str, dict], task_tags: Optional[List[str]] = None) -> List[WorkerSpec]:
    """排序：成功率（宣言先验 + 实绩平滑）降序 -> 价格升序 -> id 升序。

    实绩权重随单量增长：rate = (success + 4×claimed) / (runs + 4)——
    无实绩时按作者宣言的预估成功率，跑得越多越靠真实数据。
    """
    tags = set(task_tags or [])
    cand = [w for w in candidates if not tags or tags & set(w.capabilities)]
    if not cand:
        return []

    def key(w: WorkerSpec):
        s = stats.get(w.worker_id) or {}
        prior = float(getattr(w, "claimed_success_rate", 0.5) or 0.5)
        rate = (s.get("success", 0) + 4 * prior) / (s.get("runs", 0) + 4)
        return (-rate, w.price_gongfen, w.worker_id)

    return sorted(cand, key=key)
