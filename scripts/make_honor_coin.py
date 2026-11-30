"""Pioneer Series honor coin minter (SVG).

Obverse: a computing pioneer's monogram crest (name, years, achievement).
Reverse: the holder's nickname engraved, serial number, coin type, mint date.

Usage:
    python scripts/make_honor_coin.py --pioneer turing --holder founder \
        --nickname "謙壹" --serial 000001 --type earned

Coins are pure SVG (no binary assets): diffable, versionable, renderable on GitHub.
Minting rules live in governance/honor-coins/README.md — script is a renderer, not an authorizer.
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path
from xml.dom import minidom

# 先驱系列（均为已故先驱，肖像版权适合公共致敬；扩展名单走 RFC）
PIONEERS = {
    "turing": {"name": "ALAN TURING", "years": "1912–1954", "line": "Father of Computer Science", "initial": "T"},
    "lovelace": {"name": "ADA LOVELACE", "years": "1815–1852", "line": "The First Programmer", "initial": "A"},
    "hopper": {"name": "GRACE HOPPER", "years": "1906–1992", "line": "Mother of Compilers", "initial": "G"},
    "ritchie": {"name": "DENNIS RITCHIE", "years": "1941–2011", "line": "Creator of C and Unix", "initial": "R"},
}

TYPE_LABELS = {
    "earned": "挣得型 · SOULBOUND",
    "commemorative": "纪念型 · COMMEMORATIVE",
}


def esc(s: str) -> str:
    """XML 转义（昵称等用户输入可能包含 & < > 等）。"""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def coin_svg(pioneer_key: str, nickname: str, serial: str, coin_type: str, date: str) -> str:
    p = PIONEERS[pioneer_key]
    type_label = TYPE_LABELS[coin_type]
    nickname, name, line = esc(nickname), esc(p["name"]), esc(p["line"])
    # 反面昵称做简单的整行缩放（按字符数微调字号，中英文都居中好看）
    nick_size = 46 if len(nickname) <= 4 else (38 if len(nickname) <= 8 else 30)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 840 440" font-family="Georgia, 'Times New Roman', serif">
  <title>WorkerGuild Honor Coin · Pioneer Series · {p["name"]} · {nickname} · #{serial}</title>
  <desc>Obverse honors {p["name"]} ({p["years"]}, {p["line"]}). Reverse engraved with holder nickname "{nickname}", {type_label}, serial #{serial}, minted {date}.</desc>
  <defs>
    <radialGradient id="gold" cx="35%" cy="28%" r="80%">
      <stop offset="0%" stop-color="#fbe9a6"/>
      <stop offset="55%" stop-color="#e9c85a"/>
      <stop offset="100%" stop-color="#b98a1e"/>
    </radialGradient>
    <path id="arcTopL" d="M 62 220 A 138 138 0 0 1 338 220"/>
    <path id="arcBotL" d="M 55 220 A 145 145 0 0 0 345 220"/>
    <path id="arcTopR" d="M 482 220 A 138 138 0 0 1 758 220"/>
    <path id="arcBotR" d="M 475 220 A 145 145 0 0 0 765 220"/>
  </defs>

  <!-- ═══ 正面 OBVERSE：先驱纹章 ═══ -->
  <g>
    <circle cx="200" cy="220" r="192" fill="url(#gold)" stroke="#7a5c14" stroke-width="3"/>
    <circle cx="200" cy="220" r="181" fill="none" stroke="#8a6d1a" stroke-width="2" stroke-dasharray="3 5"/>
    <circle cx="200" cy="220" r="152" fill="none" stroke="#8a6d1a" stroke-width="1.5"/>
    <text font-size="17" fill="#6b5210" letter-spacing="2">
      <textPath xlink:href="#arcTopL" href="#arcTopL" startOffset="50%" text-anchor="middle">WORKERGUILD · 百工</textPath>
    </text>
    <text font-size="13" fill="#6b5210" letter-spacing="4">
      <textPath xlink:href="#arcBotL" href="#arcBotL" startOffset="50%" text-anchor="middle">PIONEER SERIES · 先驱系列</textPath>
    </text>
    <text x="106" y="228" font-size="15" fill="#8a6d1a" text-anchor="middle">◆</text>
    <text x="294" y="228" font-size="15" fill="#8a6d1a" text-anchor="middle">◆</text>
    <text x="200" y="216" font-size="118" font-weight="bold" fill="#7c5e12" text-anchor="middle">{p["initial"]}</text>
    <text x="200" y="272" font-size="24" font-weight="bold" fill="#5b4610" letter-spacing="3" text-anchor="middle">{p["name"]}</text>
    <text x="200" y="296" font-size="16" fill="#6b5210" letter-spacing="1" text-anchor="middle">{p["years"]}</text>
    <text x="200" y="340" font-size="15" font-style="italic" fill="#6b5210" text-anchor="middle">{p["line"]}</text>
    <g fill="#8a6d1a">
      <circle cx="118" cy="338" r="3.5"/><circle cx="132" cy="350" r="2.5"/>
      <circle cx="282" cy="338" r="3.5"/><circle cx="268" cy="350" r="2.5"/>
    </g>
  </g>

  <!-- ═══ 背面 REVERSE：持有人昵称 ═══ -->
  <g>
    <circle cx="620" cy="220" r="192" fill="url(#gold)" stroke="#7a5c14" stroke-width="3"/>
    <circle cx="620" cy="220" r="181" fill="none" stroke="#8a6d1a" stroke-width="2" stroke-dasharray="3 5"/>
    <circle cx="620" cy="220" r="152" fill="none" stroke="#8a6d1a" stroke-width="1.5"/>
    <text font-size="15" fill="#6b5210" letter-spacing="2">
      <textPath xlink:href="#arcTopR" href="#arcTopR" startOffset="50%" text-anchor="middle">HONOR COIN · 荣誉币</textPath>
    </text>
    <text font-size="12" fill="#6b5210" letter-spacing="3">
      <textPath xlink:href="#arcBotR" href="#arcBotR" startOffset="50%" text-anchor="middle">MINTED BY GUILD GOVERNANCE · 行会铸造</textPath>
    </text>
    <text x="620" y="152" font-size="15" fill="#5b4610" letter-spacing="2" text-anchor="middle">{type_label}</text>
    <text x="620" y="178" font-size="11" fill="#8a6d1a" letter-spacing="3" text-anchor="middle">NICKNAME · 持有人昵称</text>
    <rect x="505" y="190" width="230" height="64" rx="8" fill="none" stroke="#8a6d1a" stroke-width="1.5"/>
    <rect x="510" y="195" width="220" height="54" rx="6" fill="none" stroke="#8a6d1a" stroke-width="0.8" stroke-dasharray="2 3"/>
    <text x="620" y="233" font-size="{nick_size}" font-weight="bold" fill="#5b4610" text-anchor="middle">{nickname}</text>
    <text x="620" y="298" font-size="20" fill="#5b4610" letter-spacing="2" text-anchor="middle">№ {serial} / 1,000,000</text>
    <text x="620" y="326" font-size="14" fill="#6b5210" text-anchor="middle">{date}</text>
    <g fill="#8a6d1a">
      <circle cx="528" cy="292" r="3"/><circle cx="712" cy="292" r="3"/>
    </g>
  </g>
</svg>
'''


def main():
    ap = argparse.ArgumentParser(description="Mint a Pioneer Series honor coin (SVG).")
    ap.add_argument("--pioneer", required=True, choices=sorted(PIONEERS), help="obverse pioneer")
    ap.add_argument("--nickname", required=True, help="holder nickname engraved on the reverse")
    ap.add_argument("--serial", required=True, help="serial number, e.g. 000001")
    ap.add_argument("--type", dest="coin_type", default="earned", choices=["earned", "commemorative"])
    ap.add_argument("--holder", default=None, help="holder slug for the filename (default: derived from nickname)")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--out", default="governance/honor-coins/minted")
    args = ap.parse_args()

    if not re.fullmatch(r"\d{6}", args.serial):
        sys.exit("serial must be 6 digits, e.g. 000001")
    holder = args.holder or re.sub(r"[^\w-]+", "-", args.nickname.strip().lower()).strip("-") or "holder"

    svg = coin_svg(args.pioneer, args.nickname, args.serial, args.coin_type, args.date)
    minidom.parseString(svg)  # self-check: well-formed XML

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{holder}-{args.pioneer}-{args.serial}.svg"
    path.write_text(svg, encoding="utf-8")
    print(f"minted: {path}  ({PIONEERS[args.pioneer]['name']} · {args.nickname} · № {args.serial} · {args.coin_type})")


if __name__ == "__main__":
    main()
