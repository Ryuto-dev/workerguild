import io
import sys

from workerguild.cli import utf8_console


def test_utf8_console_survives_cp1252_stdout(monkeypatch):
    """模拟西欧 Windows 控制台：调用后打印中文不再抛 UnicodeEncodeError。"""
    raw = io.BytesIO()
    stdout = io.TextIOWrapper(raw, encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", stdout)
    utf8_console()
    print("工人币 · 已结算")
    stdout.flush()
    assert "工人币 · 已结算" in raw.getvalue().decode("utf-8")


def test_utf8_console_tolerates_non_reconfigurable_streams(monkeypatch):
    class Stub:
        def write(self, s):
            pass

    monkeypatch.setattr(sys, "stderr", Stub())
    utf8_console()  # 不应抛异常
