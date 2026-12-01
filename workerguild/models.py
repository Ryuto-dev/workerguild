"""Worker Spec / Verify Spec / Task 的数据模型（v0 确定性子集）。"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


@dataclass
class WorkerSpec:
    worker_id: str
    version: str
    display_name: str
    description: str
    capabilities: List[str]
    runtime: str
    entry: str
    price_gongfen: int
    timeout_s: int
    verify_file: str
    author: str
    dir: Path
    # 献纳宣言（contributions）：作者声明所需模型与预估成功率，供派单作先验
    display_name_en: str = ""  # 界面语言非中文时优先使用的展示名
    requires_model: str = ""
    claimed_success_rate: float = 0.5
    # 未验收的工人不进入自动派单；缺省 false（fail-closed），内置工人显式声明 verified: true
    verified: bool = False

    @classmethod
    def from_yaml(cls, path: Path) -> "WorkerSpec":
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        return cls(
            worker_id=raw["worker_id"],
            version=str(raw.get("version", "0.0.0")),
            display_name=raw.get("display_name", raw["worker_id"]),
            display_name_en=str(raw.get("display_name_en", "")),
            description=raw.get("description", ""),
            capabilities=list(raw.get("capabilities", [])),
            runtime=raw.get("runtime", "python"),
            entry=raw.get("entry", "run.py"),
            price_gongfen=int(raw["pricing"]["per_task"]),
            timeout_s=int(raw.get("sla", {}).get("timeout_s", 60)),
            verify_file=raw.get("verify", "verify.yaml"),
            author=raw.get("author", "unknown"),
            dir=path.parent,
            requires_model=str(raw.get("requires_model", "")),
            claimed_success_rate=float(raw.get("claimed_success_rate", 0.5)),
            verified=bool(raw.get("verified", False)),
        )


@dataclass
class VerifyRule:
    id: str
    params: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> List["VerifyRule"]:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        rules = []
        for r in raw.get("rules", []):
            rules.append(cls(id=r["id"], params={k: v for k, v in r.items() if k != "id"}))
        return rules


@dataclass
class Task:
    task_id: str
    goal: str
    worker_id: Optional[str]
    input: Dict[str, Any]
    budget_gongfen: int
    state: str = "CREATED"
    result: Optional[Dict[str, Any]] = None
    verify_report: Optional[Dict[str, Any]] = None
