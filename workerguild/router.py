"""Router v0：能力匹配 + 已验收门槛 + 统计平滑排序。

P1 升级为「向量召回 + 性价比评分」（框架 §4.2）；v0 只需确定性、可解释的规则。
"""
import logging
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from .models import WorkerSpec

log = logging.getLogger(__name__)


class Registry:
    """扫描若干目录加载 Worker Spec（内置 workers/ 在前，献纳目录在后）。

    单个坏文件只被跳过并记录到 errors——绝不让一个文件拖垮整个市场的启动。
    """

    def __init__(self, workers_dir: Path, extra_dirs: Sequence[Path] = ()):
        self.dirs = [Path(workers_dir)] + [Path(d) for d in extra_dirs]
        self.workers: Dict[str, WorkerSpec] = {}
        self.errors: Dict[str, str] = {}
        self._scan()

    def _scan(self) -> None:
        self.workers, self.errors = {}, {}
        for d in self.dirs:
            for p in sorted(d.glob("*/worker.yaml")):
                try:
                    spec = WorkerSpec.from_yaml(p)
                except Exception as e:  # noqa: BLE001 — 一个坏文件不能拖垮整个市场
                    self.errors[str(p)] = f"{type(e).__name__}: {e}"
                    log.warning("跳过无法加载的工人 %s: %s", p, e)
                    continue
                if spec.worker_id in self.workers:  # 排在前面的目录（内置）优先
                    self.errors[str(p)] = f"worker_id 重复: {spec.worker_id}"
                    continue
                self.workers[spec.worker_id] = spec
        self._sig = self._signature()

    def _signature(self):
        sig = []
        for d in self.dirs:
            for p in d.glob("*/worker.yaml"):
                try:
                    sig.append((str(p), p.stat().st_mtime_ns))
                except OSError:
                    pass
        return tuple(sig)

    def reload(self) -> None:
        """献纳新资产后热加载。"""
        self._scan()

    def maybe_reload(self) -> None:
        """磁盘上的工人清单有变化（献纳、验收、手工编辑）时自动重载——让维护者的验收命令即时生效。"""
        if self._signature() != self._sig:
            self._scan()


def rank(
    candidates: List[WorkerSpec], stats: Dict[str, dict], task_tags: Optional[List[str]] = None
) -> List[WorkerSpec]:
    """排序：只考虑已验收工人；成功率（宣言先验 + 实绩平滑）降序 -> 价格升序 -> id 升序。

    未验收（verified=false）的工人不进入自动派单——自报的成功率再高也换不来派单；
    它们只能接人工指名的任务，直到维护者验收（scripts/verify_worker.py）。

    实绩权重随单量增长：rate = (success + 4×claimed) / (runs + 4)——
    没有实绩时按作者宣言的预估成功率，跑得越多越靠真实数据。
    """
    tags = set(task_tags or [])
    cand = [
        w for w in candidates
        if w.verified and (not tags or tags & {str(c) for c in w.capabilities})
    ]
    if not cand:
        return []

    def key(w: WorkerSpec):
        s = stats.get(w.worker_id) or {}
        prior = float(getattr(w, "claimed_success_rate", 0.5) or 0.5)
        rate = (s.get("success", 0) + 4 * prior) / (s.get("runs", 0) + 4)
        return (-rate, w.price_gongfen, w.worker_id)

    return sorted(cand, key=key)
