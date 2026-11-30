# 共和银币（Republican Silver）荣誉币

> **军阀银币章法：正面大卫油画《拿破仑翻越阿尔卑斯山》，反面嘉禾环抱、镌刻持有人 ID。**
> 银色包浆、齿边、双珠圈、嘉禾纹——古朴、厚重、大气。纯 SVG 铸造（油画 base64 内嵌，单文件自包含）。

![创世人银币示例](minted/founder-000001.svg)

## 设计语言

| 元素 | 章法 |
|---|---|
| 币材 | 老银包浆：径向渐变 `#F4F4F1 → #D8DAD4 → #A6A9A2`，叠加 feTurbulence 斑驳 |
| 边 | 齿边（点状齿圈）+ 双环线，军阀银币标准形制 |
| 珠圈 | 环列圆珠一圈，正面环抱油画、反面环抱嘉禾 |
| 正面 | 大卫油画圆形嵌入（金环收边）；上缘「荣 誉 银 币」，下缘「共和二百三十五年」，两侧菱星 |
| 反面 | 嘉禾（双穗谷粒+谷芒+束带）环抱中央；持有人 ID 大字居中，上标币种类型，下镌编号与日期 |
| 字体 | 铸刻衬线（Georgia / 宋体栈），字距疏朗 |

**油画版权**：Jacques-Louis David, *Napoleon Crossing the Alps*, 1801——公有领域；裁剪稿存于
[brand/paintings/napoleon-square.jpg](../../brand/paintings/napoleon-square.jpg)，来源与年代已写入每枚币的 `<desc>`。

**可选正面画（--art）**：`alps`（默认，大卫原画）| `gallery` / `gallery2`（创始人提供的两幅馆藏画
[gallery-art-square.jpg](../../brand/paintings/gallery-art-square.jpg)、
[gallery-2-square.jpg](../../brand/paintings/gallery-2-square.jpg)，
版权出处待考——**在来源确认前仅用于内部展示，不用于正式铸造**）。登录页的徽章画从馆藏中随机轮换展示。

**历史沿革**：v0.2 的先驱系列（图灵/洛芙莱斯/霍珀/里奇纹章金币）已退役——创始人评定"不够好看"；
先驱正面可作为未来变体重新提案（走 RFC）。

## 铸造规则（脚本只是渲染器，不是授权器）

- **挣得型**：只能由荣誉账本治理流程铸造（见 [../GENESIS.md](../GENESIS.md) 与 [../../docs/COINS.md](../../docs/COINS.md)），soulbound，承载投票权；
- **纪念型**：官方限量铸造，可展示、可赠予，无投票权；
- 任何人可本地生成**预览币**，但 `minted/` 目录中登记在案的铸造必须附带治理依据（PR + 维护者评审）。

## 铸造命令

```bash
# 创世人的币（示例已铸）
python scripts/make_honor_coin.py --nickname "謙壹" --holder founder --serial 000001 --type earned

# 你的预览币
python scripts/make_honor_coin.py --nickname "你的ID" --serial 000042
```

## 已铸登记

| 文件 | 持有人 | 序号 | 类型 | 依据 |
|---|---|---|---|---|
| `minted/founder-000001.svg` | founder:xiaofango（謙壹） | 000001 | 挣得型 | 创世分配 1%（[GENESIS.md](../GENESIS.md)） |
| `minted/example-000002.svg` | 示例 | 000002 | 挣得型 | 设计展示，非真实铸造 |
| `minted/example-000003.svg` | 示例 | 000003 | 纪念型 | 设计展示 |
| `minted/example-000004.svg` | 示例 | 000004 | 纪念型 | 设计展示 |
| `minted/example-000005.svg` | 示例（Chef d'Atelier） | 000005 | 纪念型 | 设计展示（gallery 正面） |
| `minted/example-000006.svg` | 示例（Sans-Culotte） | 000006 | 纪念型 | 设计展示（gallery2 正面） |
