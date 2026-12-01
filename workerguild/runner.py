"""执行运行时 v0：子进程 + 超时隔离。

Docker/gVisor 沙箱按减法清单后置 P1；v0 的隔离边界 = 独立进程 + 超时 + 非零退出即失败。
⚠ v0 不是加固沙箱：工人代码以本进程权限直接执行，只能用于自托管 / 本机原型。
"""
import json
import os
import subprocess
import sys
from typing import Any, Dict

from .models import WorkerSpec


def run_worker(spec: WorkerSpec, payload: Dict[str, Any], timeout_s: int = None) -> Dict[str, Any]:
    timeout = timeout_s or spec.timeout_s
    # stdin/stdout 固定 UTF-8，不随系统区域设置变化：
    # 否则在 cp1252 的 Windows 上，含中文的任务在写往工人 stdin 时就会编码失败。
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    try:
        proc = subprocess.run(
            [sys.executable, spec.entry],
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=str(spec.dir),
            env=env,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"执行超时（>{timeout}s）"}
    except OSError as e:
        return {"ok": False, "error": f"无法启动工人进程: {e}"}
    if proc.returncode != 0:
        return {"ok": False, "error": f"退出码 {proc.returncode}: {proc.stderr.strip()[:300]}"}
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "error": "stdout 不是合法 JSON"}
    if not isinstance(out, dict) or "ok" not in out:
        return {"ok": False, "error": "输出缺少 ok 字段"}
    return out
