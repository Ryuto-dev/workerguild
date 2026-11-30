"""Router v0：能力匹配 + 统计平滑排序。

P1 升级为「向量召回 + 性价比评分」（框架 §4.2）；v0 只需确定性可解释的规则。
"""
from pathlib import Path
from typing import Dict, List, Optional

from .models import WorkerSpec


class Registry:
    """扫描 workers/ 目录加载全部 Worker Spec。"""

    def __init__(self, workers_dir: Path):
        self.workers: Dict[str, WorkerSpec] = {}
        for p in sorted(Path(workers_dir).glob("*/worker.yaml")):
            spec = WorkerSpec.from_yaml(p)
            self.workers[spec.worker_id] = spec


def rank(candidates: List[WorkerSpec], stats: Dict[str, dict], task_tags: Optional[List[str]] = None) -> List[WorkerSpec]:
    """排序：成功率（拉普拉斯平滑）降序 -> 价格升序 -> id 升序。全部确定性、可解释。"""
    tags = set(task_tags or [])
    cand = [w for w in candidates if not tags or tags & set(w.capabilities)]
    if not cand:
        return []

    def key(w: WorkerSpec):
        s = stats.get(w.worker_id) or {}
        rate = (s.get("success", 0) + 2) / (s.get("runs", 0) + 4)  # 无数据时保守取 0.5
        return (-rate, w.price_gongfen, w.worker_id)

    return sorted(cand, key=key)
