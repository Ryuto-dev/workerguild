"""命令行脚本公用：把控制台输出固定为 UTF-8（errors=replace）。

在 cp1252 的 Windows 上，print 中文会抛 UnicodeEncodeError——演示脚本因此在 CI 上崩溃。
"""
import sys


def utf8_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):  # 流不是 TextIOWrapper（如被测试替换）时忽略
            pass
