"""八份 README 必须保持同一副骨架。

一天之内它们就漂移过一次：新增章节或截图时八份要一起改，否则这里会挂。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
READMES = sorted(ROOT.glob("README*.md"))


def test_there_are_eight_readmes():
    assert [p.name for p in READMES] == [
        "README.es-ES.md", "README.fr-FR.md", "README.ja-JP.md", "README.ko-KR.md",
        "README.md", "README.pt-BR.md", "README.ru-RU.md", "README.zh-CN.md",
    ]


def test_every_readme_shares_the_skeleton():
    for p in READMES:
        text = p.read_text(encoding="utf-8")
        name = p.name
        assert text.count('src="brand/napoleon.svg"') == 1, f"{name}: 页首徽章"
        assert len(re.findall(r"^## ", text, re.M)) == 9, f"{name}: 二级标题数应为 9"
        assert text.count("```mermaid") == 1, f"{name}: 流程图"
        assert text.count("docs/screenshots/") == 4, f"{name}: 四张截图"
        assert re.search(r"^> \*\*.+\*\*", text, re.M), f"{name}: 顶部状态声明"
        assert text.count("⚠️") >= 1, f"{name}: 无沙箱警告"
        assert "labels/good%20first%20issue" in text, f"{name}: 入门任务入口"
        assert "CONTRIBUTION_SCORECARD.md" in text, f"{name}: 贡献计分表"
        assert "governance/GENESIS.md" in text and "SECURITY.md" in text, f"{name}: 治理与安全链接"
        for other in READMES:  # 语言切换器互链（自身一项是加粗文字，不是链接）
            if other != p:
                assert f"]({other.name})" in text, f"{name}: 缺少到 {other.name} 的链接"
        assert "{b64}" not in text


def test_every_screenshot_referenced_by_a_readme_exists():
    for p in READMES:
        for ref in re.findall(r"\((docs/screenshots/[^)]+)\)", p.read_text(encoding="utf-8")):
            assert (ROOT / ref).is_file(), f"{p.name}: {ref} 不存在"
