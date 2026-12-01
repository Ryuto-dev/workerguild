# 贡献计分表 · Contribution Scorecard v0

> **荣誉币不是钱。** 它不可消费、不可转让、不可出售，记录的是「这个项目是谁建的」，并决定治理投票权重与未来分成池的分配权重（见 [GENESIS.md](GENESIS.md) 与 [COINS.md](../docs/COINS.md)）。
> 本表是荣誉币（挣得型，soulbound）记入 [honor_ledger.yaml](honor_ledger.yaml) 的唯一依据；数值由维护者评审会核定，调整走 RFC。

> **Honor coins are not money.** They are soulbound records of contribution that carry governance weight — never spendable, transferable or for sale. This table is the only basis for minting them into the honor ledger.

## 计分表 · Scoring

| 贡献类型 · Contribution | 荣誉币 | 依据 · Evidence |
|---|---:|---|
| 文档 / 翻译修正（错别字、断链、表述）· Docs & translation fixes | 20 | PR 合并 |
| 新增一种界面语言（完整 I18N 字典 + 截图）· New UI locale | 150 | PR 合并 |
| 新增验收规则（含测试 + 协议文档）· New verify rule | 200 | PR 合并 |
| 新增一个工人（三文件契约 + 管线测试 + 通过验收）· New worker | 250 | PR 合并 + 维护者验收 |
| 修复 bug（带复现测试）· Bug fix with regression test | 100–300（按影响面） | PR 合并 |
| 安全漏洞（确认，负责任披露）· Confirmed security report | 500 | 私密报告 |
| 架构设计 / RFC 起草并被采纳 · Accepted RFC | 300 | Discussions |
| 仲裁案件 · Arbitration case | 每单 10 | 仲裁记录（上线后） |
| 里程碑奖（版本发布负责人、核心模块）· Milestone award | 1000+ | 评审会评定 |
| 纪念型荣誉币 · Commemorative coin | — | 里程碑时官方限量铸造，**无投票权** |

**量级感**：一个新工人 = 250 币 = 首期预算的 0.025%；约 40 个这样的贡献相当于创始人的 1%。

## 领取流程 · How credit works

1. PR 的「Honor ledger」栏写明贡献内容（PR 模板里已有这一栏）；
2. 维护者按本表核对，以 PR 形式更新 [honor_ledger.yaml](honor_ledger.yaml)（至少一名维护者评审）；
3. 达到里程碑的贡献者获铸**共和银币**（[honor-coins/](honor-coins/README.md)）：正面大卫油画，反面镌刻你的 ID 与编号。

## 预算 · Budget

首期铸造预算 1,000,000 枚：创始人 1%，其余 99% 只能按本表铸造。按上表量级约可支撑两千个以上的中等贡献；预算耗尽前由 RFC 决定后续规则。
