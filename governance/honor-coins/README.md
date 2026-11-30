# 先驱系列荣誉币（Pioneer Series Honor Coins）

> **正面致敬计算机先驱，背面镌刻持有人昵称。**
> 纯 SVG 设计：可 diff、可版本管理、可直接在 GitHub 上渲染。

![创世人荣誉币示例](minted/founder-turing-000001.svg)

## 设计语言

- **币材**：鎏金渐变（`#fbe9a6 → #e9c85a → #b98a1e`），锯齿边环 + 双内环，雕版衬线字体；
- **正面（Obverse）**：先驱姓名首字母大字纹章居中，下承姓名、生卒年与一句成就铭文；上弧「WORKERGUILD · 百工」，下弧「PIONEER SERIES · 先驱系列」；
- **背面（Reverse）**：中央双框雕版区镌刻**持有人昵称**，上方币种类型（挣得型 SOULBOUND / 纪念型 COMMEMORATIVE），下方流水号 `№ xxxxxx / 1,000,000` 与铸造日期；上弧「HONOR COIN · 荣誉币」，下弧「MINTED BY GUILD GOVERNANCE · 行会铸造」。

## 首批先驱名单（均为已故先驱）

| 先驱 | 生卒 | 铭文 |
|---|---|---|
| Alan Turing 图灵 | 1912–1954 | Father of Computer Science |
| Ada Lovelace 洛芙莱斯 | 1815–1852 | The First Programmer |
| Grace Hopper 霍珀 | 1906–1992 | Mother of Compilers |
| Dennis Ritchie 里奇 | 1941–2011 | Creator of C & Unix |

扩展名单（如 von Neumann、Hamilton、Knuth 等）走 RFC 提议。**只收录已故先驱**——在世人物的肖像使用需要本人书面同意。

## 关于肖像的说明（诚实条款）

当前版本使用**字母纹章（monogram crest）**而非真实肖像，原因有二：SVG 手绘人像难以体面；先驱照片的授权需逐一核对。若后续使用真实肖像，规则如下：

1. 仅使用**公有领域**图像（如 Wikimedia Commons 的公版照片），并在 SVG `<desc>` 中注明来源与许可；
2. 授权不明的一律不采用；
3. 每枚币的 `<desc>` 保留先驱生平事实，作为 educational fair use 的记录。

## 铸造规则（脚本只是渲染器，不是授权器）

- **挣得型**：只能由荣誉账本治理流程铸造（见 [../GENESIS.md](../GENESIS.md) 与 [../../docs/COINS.md](../../docs/COINS.md)），soulbound，承载投票权；
- **纪念型**：官方限量铸造，可展示、可赠予，无投票权；
- 任何人都可本地生成**预览币**玩，但 `minted/` 目录中登记在案的铸造必须附带治理依据（PR + 维护者评审）。

## 铸造命令

```bash
# 创世人的币（示例已铸）
python scripts/make_honor_coin.py --pioneer turing --holder founder --nickname "謙壹" --serial 000001 --type earned

# 你的预览币
python scripts/make_honor_coin.py --pioneer lovelace --nickname "你的昵称" --serial 000042
```

## 已铸登记

| 文件 | 持有人 | 先驱 | 序号 | 类型 | 依据 |
|---|---|---|---|---|---|
| `minted/founder-turing-000001.svg` | founder:xiaofango（謙壹） | Turing | 000001 | 挣得型 | 创世分配 1%（[GENESIS.md](../GENESIS.md)） |
| `minted/example-lovelace-000002.svg` | 示例 | Lovelace | 000002 | 挣得型 | 设计展示，非真实铸造 |
| `minted/example-hopper-000003.svg` | 示例 | Hopper | 000003 | 纪念型 | 设计展示 |
| `minted/example-ritchie-000004.svg` | 示例 | Ritchie | 000004 | 纪念型 | 设计展示 |
