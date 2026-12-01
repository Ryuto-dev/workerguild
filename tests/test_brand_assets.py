"""品牌资产守卫：曾有一次把带占位符的 SVG 提交了上去，页眉 logo 因此显示为破图。"""
import re
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parent.parent
SVGS = sorted((ROOT / "brand").glob("*.svg")) + sorted((ROOT / "governance" / "honor-coins" / "minted").glob("*.svg"))


def test_brand_svgs_exist():
    assert len(SVGS) >= 5


def test_brand_svgs_are_well_formed_and_fully_rendered():
    for p in SVGS:
        text = p.read_text(encoding="utf-8")
        minidom.parseString(text)  # 良构 XML
        assert "{b64}" not in text, f"未填充的模板占位符: {p}"
        for href in re.findall(r'(?:xlink:)?href="([^"]*)"', text):
            # 嵌入图片必须带真实数据；指向内部 id（如 url 片段、#m）的除外
            if href.startswith("data:image"):
                assert len(href) > 1000, f"嵌入图片没有数据: {p}"
