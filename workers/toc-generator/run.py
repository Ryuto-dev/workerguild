import json
import re
import sys

TOC_HEAD_RE = re.compile(r"^#{1,6}\s*(目录|Table of Contents|TOC)\s*$", re.I)


def anchor(t: str) -> str:
    t = t.strip().lower()
    t = re.sub(r"[^\w\u4e00-\u9fff\- ]", "", t)
    return t.replace(" ", "-")


def build_items(text: str):
    items = []
    for m in re.finditer(r"^(#{2,6})\s+(.+?)\s*#*\s*$", text, re.M):
        lv, title = len(m.group(1)), m.group(2).strip()
        items.append((lv, title, anchor(title)))
    return items


def render_toc(items) -> str:
    lines = [f"{'  ' * (lv - 2)}- [{t}](#{a})" for lv, t, a in items]
    return "## 目录\n\n" + "\n".join(lines) + "\n"


def replace_toc(text: str, block: str) -> str:
    """已有目录则原位刷新；否则插到首个 H1 后（无 H1 放最前）。"""
    lines = text.splitlines()
    out, i, replaced = [], 0, False
    while i < len(lines):
        if TOC_HEAD_RE.match(lines[i]):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("#"):
                j += 1
            out.append(block.rstrip("\n"))
            replaced = True
            i = j
            continue
        out.append(lines[i])
        i += 1
    if not replaced:
        if lines and lines[0].startswith("# "):
            rest = lines[1:]
            out = [lines[0], "", block.rstrip("\n")] + ([""] + rest if rest else [])
        else:
            out = [block.rstrip("\n")] + lines
    return "\n".join(out) + "\n"


def main():
    payload = json.loads(sys.stdin.read())
    text = payload["input"]["content"].rstrip("\n")
    items = build_items(text)
    if not items:
        print(json.dumps({"ok": False, "error": "没有可生成目录的标题（需要 H2-H6）"}, ensure_ascii=False))
        return
    out = replace_toc(text, render_toc(items))
    print(json.dumps({"ok": True, "output": {"content": out}, "metrics": {"toc_items": len(items)}}, ensure_ascii=False))


main()
