"""献纳（Contribution）：上传工人、登记 Skill/MCP 资产。

安全模型（v0，自托管原型）：
- 上传的工人落盘到 state/uploads/workers/（git 忽略），不进入仓库的 workers/ 目录；
- 新工人缺省 **未验收**（verified=false）：只能接人工指名的任务，不进入自动派单，
  直到维护者用 scripts/verify_worker.py 验收；
- 工人代码以子进程直接执行，**没有沙箱**——容器沙箱为 P1（框架 §13.3），公网部署前必须落地。
"""
import json
import re
from pathlib import Path
from typing import Any, Dict, List

import yaml

ID_RE = re.compile(r"^[a-z0-9-]{2,32}$")
CAP_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")


def _clean(text: str, what: str, limit: int) -> str:
    """去首尾空白；拒绝控制字符（含换行）——杜绝在写入清单时夹带结构。"""
    text = (text or "").strip()
    if any(ord(ch) < 32 for ch in text):
        raise ValueError(f"{what}不能包含换行或控制字符")
    if len(text) > limit:
        raise ValueError(f"{what}不能超过 {limit} 字")
    return text


def validate_capabilities(capabilities: List[str]) -> List[str]:
    caps: List[str] = []
    for c in capabilities or []:
        c = (c or "").strip()
        if not c:
            continue
        if not CAP_RE.match(c):
            raise ValueError("能力标签需为 1-32 位小写字母/数字/下划线/连字符，且以字母或数字开头")
        if c not in caps:
            caps.append(c)
    if not caps:
        raise ValueError("至少一个能力标签")
    return caps


def create_worker(
    workers_dir: Path,
    *,
    worker_id: str,
    display_name: str,
    description: str,
    capabilities: List[str],
    price_gongfen: int,
    timeout_s: int,
    author: str,
    requires_model: str = "",
    claimed_success_rate: float = 0.5,
    code: str,
    verified: bool = False,
) -> Path:
    """按三文件契约落盘一个工人（含献纳宣言字段），返回其目录。"""
    if not ID_RE.match(worker_id or ""):
        raise ValueError("资产 ID 需为 2-32 位小写字母/数字/连字符")
    d = Path(workers_dir) / worker_id
    if d.exists():
        raise ValueError(f"资产 ID 已存在: {worker_id}")
    if not code or not code.strip():
        raise ValueError("worker 需要提交 run.py 代码")
    if not (0 < price_gongfen <= 100 * 10**6):
        raise ValueError("定价需在 (0, 100] 工人币")
    if not (5 <= timeout_s <= 600):
        raise ValueError("超时需在 5-600 秒")
    if not (0.01 <= claimed_success_rate <= 0.99):
        raise ValueError("预估成功率需在 1%-99%")
    caps = validate_capabilities(capabilities)

    manifest = {
        "worker_id": worker_id,
        "version": "0.1.0",
        "display_name": _clean(display_name, "名称", 60) or worker_id,
        "description": _clean(description, "说明", 500),
        "capabilities": caps,
        "runtime": "python",
        "entry": "run.py",
        "pricing": {"unit": "gongfen", "per_task": int(price_gongfen)},
        "sla": {"timeout_s": int(timeout_s)},
        "verify": "verify.yaml",
        "author": _clean(author, "作者", 64),
        "requires_model": _clean(requires_model, "所需模型", 80),
        "claimed_success_rate": float(claimed_success_rate),
        "verified": bool(verified),
    }

    d.mkdir(parents=True)
    (d / "run.py").write_text(code, encoding="utf-8")
    (d / "verify.yaml").write_text(
        "# 献纳资产的默认验收包：仅检查产出非空；维护者验收前不应让它进入自动派单\nrules:\n  - id: output_nonempty\n",
        encoding="utf-8",
    )
    # worker.yaml 最后写：Registry 只认带 worker.yaml 的目录，中途失败不会留下「半加载」的工人
    (d / "worker.yaml").write_text(
        yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    return d


def load_assets(state_dir: Path) -> List[Dict[str, Any]]:
    f = Path(state_dir) / "assets.json"
    if not f.exists():
        return []
    return json.loads(f.read_text(encoding="utf-8"))


def save_asset(state_dir: Path, entry: Dict[str, Any]) -> None:
    f = Path(state_dir) / "assets.json"
    data = load_assets(state_dir)
    data.append(entry)
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
