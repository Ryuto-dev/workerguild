# 创世治理记录（Genesis）

> 日期：2026-11-30 · 状态：模拟期虚拟记账（真实支付上线后按治理文档兑现，见框架 §6.4）

创世人的荣誉币已铸造：**Turing 面 × 昵称「謙壹」背面，编号 № 000001** ——
[governance/honor-coins/minted/founder-turing-000001.svg](honor-coins/minted/founder-turing-000001.svg)（设计规范见 [honor-coins/README.md](honor-coins/README.md)）。

## 荣誉币创世分配

本文件是**挣得型荣誉币**的创世账本（[honor_ledger.yaml](honor_ledger.yaml)）。

- 首期铸造预算：**1,000,000 枚**
- 创始人创世分配：**10,000 枚（1%）**——发起人的决定，主动远低于 15% 单账号投票权重上限
- 其余 **99% 只能通过公开贡献计分规则铸造**（代码、仲裁、运营、上架优质工人、交付悬赏），任何人都不能凭权限增发

## 为什么只有 1%

治理的意义在于「后来者有机会」。创始人从 1% 起步，把 99% 留给全体贡献者，
这本身就是对「全世界的人贡献能力并折现」这一项目愿景的第一份承诺。

## 账本变更规则

1. 变更必须通过 Pull Request，至少一名维护者评审通过；
2. 挣得型铸造必须附贡献依据（commit / 仲裁案号 / 运营记录），评审会核定；
3. 投票权重 = 挣得币 × 时间衰减因子，单账号上限 15%，详见 [docs/PROJECT_FRAMEWORK.md §10.1](../docs/PROJECT_FRAMEWORK.md)；
4. 速览见 [docs/COINS.md](../docs/COINS.md)。

**发放工具**：分成池的分配计算用 `python scripts/calc_payout.py --pool <金额>`（只算不发，
整数守恒）。真实支付 = 该计算 + 人工审批 + 持牌通道打款，P1 激活。

## 当前角色

| 角色 | 谁 | 依据 |
|---|---|---|
| 创始人（founder:xiaofango） | @Xiaofango | 项目发起，创世分配 1% |
| 首批维护者 | 创始人兼任 | 分成池激活前由创始人 + 维护者 RFC 治理（框架 §10.1 渐进路线） |
