import json
import re
import sys


def clean(text: str) -> str:
    lines = [ln.rstrip() for ln in text.splitlines()]
    lines = [re.sub(r"^(\s*)[*+]\s+", r"\1- ", ln) for ln in lines]  # 统一列表符号
    text = "\n".join(lines)
    text = re.sub(r"\n{4,}", "\n\n\n", text)                          # 收敛过多空行
    text = re.sub(r"([^\n])\n(#{1,6}\s)", r"\1\n\n\2", text)         # 标题前补空行
    text = re.sub(r"(#{1,6}[^\n]*)\n([^\n#])", r"\1\n\n\2", text)    # 标题后补空行
    if text and not text.endswith("\n"):
        text += "\n"
    return text


def main():
    payload = json.loads(sys.stdin.read())
    src = payload["input"]["content"]
    out = clean(src)
    print(json.dumps({"ok": True, "output": {"content": out}, "metrics": {"changed": out != src}}, ensure_ascii=False))


main()
