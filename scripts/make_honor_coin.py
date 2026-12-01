"""共和银币（Republican Silver）荣誉币铸造器 —— 军阀银币风格。

章法（参照民国军阀银币）：
- 正面：大卫油画《拿破仑翻越阿尔卑斯山》（1801，公有领域）圆形嵌入币心，
  外环珠圈，上缘「荣 誉 银 币」，下缘「共和二百三十五年」；
- 反面：嘉禾环抱中央，镌刻持有人 ID、币种类型与编号；
- 币面：老银包浆（径向渐变 + feTurbulence 斑驳）、齿边、双珠圈。

用法：
    python scripts/make_honor_coin.py --nickname "謙壹" --serial 000001 --type earned

油画以 base64 内嵌，铸出的 SVG 单文件自包含。脚本只是渲染器，不是授权器：
登记铸造须附治理依据（governance/honor-coins/README.md）。
"""
import argparse
import base64
import datetime as dt
import re
import sys
from pathlib import Path
from xml.dom import minidom

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workerguild.cli import utf8_console  # noqa: E402

TYPE_LABELS = {
    "earned": "挣得型 · SOULBOUND",
    "commemorative": "纪念型 · COMMEMORATIVE",
}

# 币心可选画：alps = 大卫原画（公有领域）；gallery = 创始人提供的馆藏画
ARTS = {
    "alps": (
        Path(__file__).resolve().parent.parent / "brand" / "paintings" / "napoleon-square.jpg",
        "Napoleon Crossing the Alps, Jacques-Louis David, 1801 — public domain",
    ),
    "gallery": (
        Path(__file__).resolve().parent.parent / "brand" / "paintings" / "gallery-art-square.jpg",
        "Gallery art contributed by the founder (provenance to be confirmed) — brand/paintings/",
    ),
    "gallery2": (
        Path(__file__).resolve().parent.parent / "brand" / "paintings" / "gallery-2-square.jpg",
        "Gallery art II contributed by the founder (provenance to be confirmed) — brand/paintings/",
    ),
}


def painting_element(cx: int, cy: int, art: str = "alps", r: int = 127) -> str:
    """币心油画：圆形裁剪 + 金环。"""
    b64 = base64.b64encode(ARTS[art][0].read_bytes()).decode()
    return f"""
  <g>
    <clipPath id="obv{cx}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
    <image x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}"
      preserveAspectRatio="xMidYMid slice" clip-path="url(#obv{cx})"
      xlink:href="data:image/jpeg;base64,{b64}" href="data:image/jpeg;base64,{b64}"/>
    <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#9A9165" stroke-width="3.5"/>
    <circle cx="{cx}" cy="{cy}" r="{r + 6}" fill="none" stroke="#8B8E86" stroke-width="1.2"/>
  </g>"""

# ── 嘉禾（谷穗）环 ──────────────────────────────────────────────────────
def grain_wreath(cx: int, cy: int) -> str:
    left_pts = [(-14, 80), (-34, 64), (-50, 44), (-60, 22), (-64, -2), (-62, -26), (-55, -48), (-44, -66)]
    parts = [
        f'<path d="M {cx-6} {cy+92} C {cx-60} {cy+70} {cx-85} {cy+10} {cx-68} {cy-58}" '
        f'stroke="#6F736D" stroke-width="2.4" fill="none"/>',
        f'<path d="M {cx+6} {cy+92} C {cx+60} {cy+70} {cx+85} {cy+10} {cx+68} {cy-58}" '
        f'stroke="#6F736D" stroke-width="2.4" fill="none"/>',
    ]
    for dx, dy in left_pts:  # 左穗粒
        tilt = -68 + (dy + 66) * 0.55
        parts.append(f'<ellipse cx="{cx+dx}" cy="{cy+dy}" rx="6" ry="2.6" fill="#6F736D" transform="rotate({tilt:.0f} {cx+dx} {cy+dy})"/>')
        parts.append(f'<ellipse cx="{cx-dx}" cy="{cy+dy}" rx="6" ry="2.6" fill="#6F736D" transform="rotate({-tilt:.0f} {cx-dx} {cy+dy})"/>')
    # 谷芒（须）
    for dx, dy in left_pts[::2]:
        parts.append(f'<path d="M {cx+dx-5} {cy+dy-2} l -7 -4" stroke="#8B8E86" stroke-width="1"/>')
        parts.append(f'<path d="M {cx-dx+5} {cy+dy-2} l 7 -4" stroke="#8B8E86" stroke-width="1"/>')
    # 底部束带
    parts.append(f'<path d="M {cx-10} {cy+90} l 10 6 l 10 -6" stroke="#6F736D" stroke-width="2.2" fill="none"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy+94}" r="2.6" fill="#6F736D"/>')
    return "\n".join(parts)


def coin_face(cx: int, cy: int) -> str:
    """银币币面基础：包浆盘、齿边、双环。"""
    return f"""
  <g>
    <circle cx="{cx}" cy="{cy}" r="205" fill="url(#ag)" stroke="#7E817A" stroke-width="3"/>
    <circle cx="{cx}" cy="{cy}" r="197" fill="none" stroke="#8B8E86" stroke-width="5" stroke-dasharray="2.5 3.6"/>
    <circle cx="{cx}" cy="{cy}" r="188" fill="none" stroke="#9A9D95" stroke-width="1"/>
    <circle cx="{cx}" cy="{cy}" r="152" fill="none" stroke="#6F736D" stroke-width="5"
      stroke-dasharray="0.1 9.9" stroke-linecap="round"/>
    <circle cx="{cx}" cy="{cy}" r="143" fill="none" stroke="#9A9D95" stroke-width="1.2"/>
    <circle cx="{cx}" cy="{cy}" r="139" fill="#ECEDE8"/>
    <circle cx="{cx}" cy="{cy}" r="205" fill="#3B3E39" filter="url(#patina)" opacity="0.08"/>
  </g>"""


def coin_svg(nickname: str, serial: str, coin_type: str, date: str, art: str = "alps") -> str:
    type_label = TYPE_LABELS[coin_type]
    nick = esc(nickname)
    nick_size = 62 if len(nickname) <= 2 else (50 if len(nickname) <= 4 else (38 if len(nickname) <= 8 else 28))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
  viewBox="0 0 880 460" font-family="Georgia,'Songti SC','STSong','SimSun',serif">
  <title>WorkerGuild 共和银币 · Republican Silver · {nick} · № {serial}</title>
  <desc>Warlord-silver style honor coin. Obverse: {ARTS[art][1]}, beaded ring,
  legend 荣誉银币, year 共和二百三十五年. Reverse: grain wreath (嘉禾),
  holder ID "{nickname}", {type_label}, serial № {serial}, minted {date}.</desc>
  <defs>
    <radialGradient id="ag" cx="38%" cy="30%" r="85%">
      <stop offset="0%" stop-color="#F4F4F1"/>
      <stop offset="55%" stop-color="#D8DAD4"/>
      <stop offset="100%" stop-color="#A6A9A2"/>
    </radialGradient>
    <filter id="patina" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="3" seed="7" result="n"/>
      <feColorMatrix in="n" type="matrix"
        values="0 0 0 0 0.36  0 0 0 0 0.35  0 0 0 0 0.31  0 0 0 0.9 0"/>
    </filter>
    <path id="aTopL" d="M 55 230 A 165 165 0 0 1 385 230"/>
    <path id="aBotL" d="M 48 230 A 172 172 0 0 0 392 230"/>
    <path id="aTopR" d="M 495 230 A 165 165 0 0 1 825 230"/>
    <path id="aBotR" d="M 488 230 A 172 172 0 0 0 832 230"/>
  </defs>

  <!-- ═══ 正面：拿破仑骑马 ═══ -->
  {coin_face(220, 230)}
  <text font-size="30" fill="#4A4E49" letter-spacing="14" font-weight="500">
    <textPath xlink:href="#aTopL" href="#aTopL" startOffset="50%" text-anchor="middle">荣 誉 银 币</textPath>
  </text>
  <text font-size="19" fill="#4A4E49" letter-spacing="5">
    <textPath xlink:href="#aBotL" href="#aBotL" startOffset="50%" text-anchor="middle">共和二百三十五年</textPath>
  </text>
  <text x="42" y="237" font-size="13" fill="#5A5E58" text-anchor="middle">◆</text>
  <text x="398" y="237" font-size="13" fill="#5A5E58" text-anchor="middle">◆</text>
  {painting_element(220, 230, art)}

  <!-- ═══ 反面：嘉禾环抱 · 持有人 ID ═══ -->
  {coin_face(660, 230)}
  <text font-size="17" fill="#4A4E49" letter-spacing="3">
    <textPath xlink:href="#aTopR" href="#aTopR" startOffset="50%" text-anchor="middle">WORKERGUILD · 百工</textPath>
  </text>
  <text font-size="13" fill="#4A4E49" letter-spacing="2">
    <textPath xlink:href="#aBotR" href="#aBotR" startOffset="50%" text-anchor="middle">行会铸造 · MINTED BY THE GUILD</textPath>
  </text>
  <text x="482" y="237" font-size="13" fill="#5A5E58" text-anchor="middle">◆</text>
  <text x="838" y="237" font-size="13" fill="#5A5E58" text-anchor="middle">◆</text>
  {grain_wreath(660, 230)}
  <text x="660" y="164" font-size="12" fill="#5A5E58" letter-spacing="3" text-anchor="middle">{type_label}</text>
  <text x="660" y="178" font-size="10.5" fill="#8B8E86" letter-spacing="4" text-anchor="middle">持有人 · HOLDER</text>
  <text x="660" y="{230 + nick_size * 0.36}" font-size="{nick_size}" fill="#3F4440" letter-spacing="6" text-anchor="middle">{nick}</text>
  <text x="660" y="292" font-size="16" fill="#4A4E49" letter-spacing="3" text-anchor="middle">№ {serial}</text>
  <text x="660" y="314" font-size="11.5" fill="#8B8E86" letter-spacing="2" text-anchor="middle">{date}</text>
</svg>
"""


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def main():
    utf8_console()
    ap = argparse.ArgumentParser(description="Mint a Republican Silver honor coin (SVG, warlord-dollar style).")
    ap.add_argument("--nickname", required=True, help="holder ID engraved on the reverse")
    ap.add_argument("--serial", required=True, help="serial number, e.g. 000001")
    ap.add_argument("--type", dest="coin_type", default="earned", choices=["earned", "commemorative"])
    ap.add_argument("--art", default="alps", choices=["alps", "gallery", "gallery2"], help="obverse artwork")
    ap.add_argument("--holder", default=None, help="holder slug for the filename (default: derived from nickname)")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--out", default="governance/honor-coins/minted")
    args = ap.parse_args()

    if not re.fullmatch(r"\d{6}", args.serial):
        sys.exit("serial must be 6 digits, e.g. 000001")
    holder = args.holder or re.sub(r"[^\w-]+", "-", args.nickname.strip().lower()).strip("-") or "holder"

    svg = coin_svg(args.nickname, args.serial, args.coin_type, args.date, args.art)
    minidom.parseString(svg)  # 自检：良构 XML

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{holder}-{args.serial}.svg"
    path.write_text(svg, encoding="utf-8")
    print(f"minted: {path}  ({args.nickname} · № {args.serial} · {args.coin_type})")


if __name__ == "__main__":
    main()
