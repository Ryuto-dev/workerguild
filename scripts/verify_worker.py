"""维护者工具：验收 / 撤销验收一个已上传的工人。

未验收的工人只能接人工指名的任务；验收（verified: true）后进入自动派单。
验收前请核对它的 run.py 与 verify.yaml——自动派单的每一单都以那份验收包为准。

用法：
    python scripts/verify_worker.py --worker upper-shouter            # 验收
    python scripts/verify_worker.py --worker upper-shouter --revoke   # 撤销
    python scripts/verify_worker.py --state other/state --worker ...  # 指定数据目录
"""
import argparse
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workerguild.cli import utf8_console  # noqa: E402


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description="验收或撤销验收一个已上传的工人")
    ap.add_argument("--worker", required=True, help="工人 ID（其目录名）")
    ap.add_argument("--state", default="state", help="平台数据目录（默认 state）")
    ap.add_argument("--revoke", action="store_true", help="撤销验收而不是验收")
    args = ap.parse_args()

    path = Path(args.state) / "uploads" / "workers" / args.worker / "worker.yaml"
    if not path.exists():
        sys.exit(f"找不到已上传的工人: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    data["verified"] = not args.revoke
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"{args.worker}: verified = {data['verified']}")


if __name__ == "__main__":
    main()
