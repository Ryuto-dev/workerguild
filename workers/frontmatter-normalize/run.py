import datetime as dt
import json
import re
import sys

import yaml


def split_fm(text: str):
    """返回 (frontmatter dict, body)。无 frontmatter 时从首个 H1 推断 title。"""
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            fm = yaml.safe_load(parts[1]) or {}
            if isinstance(fm, dict):
                return fm, parts[2].lstrip("\n")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    title = m.group(1).strip() if m else "Untitled"
    return {"title": title}, text


def main():
    payload = json.loads(sys.stdin.read())
    src = payload["input"]["content"]
    opts = payload["input"].get("options") or {}

    fm, body = split_fm(src)
    fm.setdefault("title", opts.get("title", "Untitled"))
    fm.setdefault("date", opts.get("date", dt.date.today().isoformat()))

    block = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip()
    out = f"---\n{block}\n---\n\n{body.rstrip()}\n"
    print(json.dumps({"ok": True, "output": {"content": out}, "metrics": {"keys": sorted(fm)}}, ensure_ascii=False))


main()
