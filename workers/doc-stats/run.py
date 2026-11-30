import json
import re
import sys


def main():
    payload = json.loads(sys.stdin.read())
    text = payload["input"]["content"]
    # 拉丁词 + CJK 逐字计数
    words = re.findall(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]", text)
    headings = [m.group(2).strip() for m in re.finditer(r"^(#{1,6})\s+(.+)$", text, re.M)]
    stats = {
        "chars": len(text),
        "words": len(words),
        "reading_minutes": max(1, round(len(words) / 200)),
        "headings": headings,
        "heading_count": len(headings),
    }
    print(json.dumps({"ok": True, "output": stats}, ensure_ascii=False))


main()
