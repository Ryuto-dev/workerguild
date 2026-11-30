"""献纳（Contribution）：上传工人、登记 Skill/MCP 资产。

v0 信任模型：自托管原型，上传的 run.py 以子进程直接执行；
容器沙箱（"厚防护"）为 P1（框架 §13.3）——公网部署前必须落地。
"""
import json
import re
from pathlib import Path
from typing import Any, Dict, List

ID_RE = re.compile(r"^[a-z0-9-]{2,32}$")


def _yq(s: str) -> str:
    """YAML 双引号安全化。"""
    return str(s).replace("\\", "\\\\").replace('"', '\\"')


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
    caps = ", ".join(c.strip() for c in capabilities if c.strip())
    if not caps:
        raise ValueError("至少一个能力标签")

    d.mkdir(parents=True)
    (d / "worker.yaml").write_text(
        f"""worker_id: {worker_id}
version: 0.1.0
display_name: "{_yq(display_name or worker_id)}"
description: "{_yq(description)}"
capabilities: [{caps}]
runtime: python
entry: run.py
pricing:
  unit: gongfen
  per_task: {int(price_gongfen)}
sla:
  timeout_s: {int(timeout_s)}
verify: verify.yaml
author: "{_yq(author)}"
requires_model: "{_yq(requires_model)}"
claimed_success_rate: {claimed_success_rate}
""",
        encoding="utf-8",
    )
    (d / "verify.yaml").write_text(
        "# 献纳资产的默认验收包：仅检查产出非空；作者应按承诺加强\nrules:\n  - id: output_nonempty\n",
        encoding="utf-8",
    )
    (d / "run.py").write_text(code, encoding="utf-8")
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
