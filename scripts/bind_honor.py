"""维护者工具：把荣誉账本里的一个 holder 绑定到平台账户。

网页钱包里的荣誉币只认这里的显式绑定，不按用户名推断
（否则任何人注册一个同名账户就能冒领显示）。绑定前请先在平台外核实身份。

用法：
    python scripts/bind_honor.py --holder founder:xiaofango --account xiaofango
    python scripts/bind_honor.py --list                 # 查看现有绑定
    python scripts/bind_honor.py --state other/state --holder ... --account ...
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workerguild.auth import UserStore  # noqa: E402
from workerguild.cli import utf8_console  # noqa: E402


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description="把荣誉账本的 holder 绑定到平台账户")
    ap.add_argument("--holder", help="荣誉账本里的 holder，如 founder:xiaofango")
    ap.add_argument("--account", help="已注册的平台账户名")
    ap.add_argument("--state", default="state", help="平台数据目录（默认 state）")
    ap.add_argument("--list", action="store_true", help="列出现有绑定")
    args = ap.parse_args()

    db = Path(args.state) / "users.sqlite"
    if not db.exists():
        sys.exit(f"找不到平台数据目录（{db}）：请先启动一次服务，或用 --state 指定")
    store = UserStore(db)
    if args.list:
        rows = store.list_honor_bindings()
        print("\n".join(f"{h} -> {u}" for h, u in rows) or "(no bindings)")
        return
    if not (args.holder and args.account):
        sys.exit("需要 --holder 与 --account（或用 --list）")
    try:
        store.bind_honor(args.holder, args.account)
    except ValueError as e:
        sys.exit(str(e))
    print(f"bound: {args.holder} -> {args.account}")


if __name__ == "__main__":
    main()
