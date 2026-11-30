"""执行运行时 v0：子进程 + 超时隔离。

Docker/gVisor 沙箱按减法清单后置 P1；v0 的隔离边界 = 独立进程 + 超时 + 非零退出即失败。
"""
import json
import subprocess
import sys
from typing import Any, Dict

from .models import WorkerSpec


def run_worker(spec: WorkerSpec, payload: Dict[str, Any], timeout_s: int = None) -> Dict[str, Any]:
    timeout = timeout_s or spec.timeout_s
    try:
        proc = subprocess.run(
            [sys.executable, spec.entry],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(spec.dir),
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"执行超时（>{timeout}s）"}
    if proc.returncode != 0:
        return {"ok": False, "error": f"退出码 {proc.returncode}: {proc.stderr.strip()[:300]}"}
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "error": "stdout 不是合法 JSON"}
    if not isinstance(out, dict) or "ok" not in out:
        return {"ok": False, "error": "输出缺少 ok 字段"}
    return out
