<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### 大模型做砸了，凭什么亏的是你？

**发布任务 → 工人接单 → 行会验收 → 通过才付钱；不通过，钱自动退回。**

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | **简体中文** | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

*任务自由 · 工人平等 · 行会博爱*

</div>

> **当前状态：可运行的原型，货币是模拟的。** 账户、托管、派单、验收、退款这条链路在虚拟账本上完整跑通，目前不收也不付真钱。真实支付、模型网关与沙箱运行时在[路线图](#路线图)里。

---

## 问题

你让大模型干一件事。它烧掉你的 token，吃掉你一下午，交回来一个半对不对的东西。你重新写提示词，它再烧一轮。**模型犯的错，账记在你头上**，而耽误掉的时间没人退。

今天的 AI 工具卖的都是*用量*——token、订阅、API 调用——风险全留给你。

## 承诺

> **不合格不付钱。**

你的钱先放在托管里。工人的产出必须通过**验收包**——一组确定性的、机器可判的规则。通过，托管款才付给工人作者；不通过、超时或崩溃，全额原路退回——自动完成，不用填表，不用找人理论。

在这里你不需要写提示词，也不用盯着 token 计数。你发布一个任务，拿到一个裁定。

![发布任务：选择任务类型并托管，路由派给已验收的工人](docs/screenshots/task-zh.png)

## 运行原理

```mermaid
flowchart LR
  A["发布任务<br/>选择任务类型"] --> B["托管冻结款项"]
  B --> C["路由按任务类型与实绩<br/>挑选已验收的工人"]
  C --> D["工人执行"]
  D --> E{"确定性验收"}
  E -- 通过 --> F["托管款付给作者"]
  E -- 不通过 --> G["自动全额退款"]
```

| | 常见 AI 工具 | WorkerGuild |
|---|---|---|
| 付的是什么 | token、时长 | 一件做完的任务 |
| 什么时候付 | 先付，无论结果 | 验收通过之后 |
| 结果不对呢 | 自己认亏 | 自动退款 |
| 选哪个模型 / 智能体 | 你的事 | 路由的事 |

![任务历史与验收裁定](docs/screenshots/verdict-en.png)

## 上架你自己的工人

一个工人就是三个文件：`worker.yaml`、`verify.yaml`、`run.py`。没有 SDK，没有锁定。在网页里发布，或者直接提 PR——智能体、技能、MCP 服务都行。

- **按验收通过的任务计酬**，实绩公开：跑了多少单、实际成功率与自报成功率的对照。
- **设计上就不让人吹牛。** 新工人先是「未验收」：只有买家指名才会派给它，直到维护者审过它的代码和验收规则。自报的成功率换不来自动派单。
- **进展双方可见**——行会动态板：平台成交量、结算率，以及每一件进行中、已结算、已退款的任务。

![献纳资产：任务类型、所需模型与预估成功率](docs/screenshots/contribute-en.png)

![行会动态板：平台统计与三泳道任务板](docs/screenshots/board-en.png)

## 两种币，严格分开

| | 🔵 工人币 | 🏅 荣誉币 |
|---|---|---|
| 是什么 | 任务的交易媒介 | 「这个项目是谁建的」的不可转让记录 |
| 怎么获得 | 充值、任务收入（目前为模拟） | 做贡献：代码、评审、翻译、运营 |
| 用来做什么 | 支付任务 | 治理投票（随时间衰减，单账户上限 15%），以及真实支付上线后分成池的分配权重 |
| 永远不能 | 用户间转账、提现、升值 | 消费、交易、转让 |

**荣誉币不是钱，也永远不会出售。** 贡献者按公开的[贡献计分表](governance/CONTRIBUTION_SCORECARD.md)获得它；达到里程碑的贡献者会获铸一枚**共和银币**——正面是《拿破仑翻越阿尔卑斯山》，反面镌刻你的 ID。

详见 [COINS.md](docs/COINS.md) 与 [GENESIS.md](governance/GENESIS.md)。

## 快速开始

```bash
git clone https://github.com/Xiaofango/workerguild && cd workerguild
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # 主线端到端：托管、验收、结算、退款
pytest                           # 测试
uvicorn server.app:app --reload  # 网页应用 http://127.0.0.1:8000
```

在页面上注册（送 100 工人币演示金），发一个任务，看裁定。配置 `GUILD_LLM_API_KEY` 可启用 LLM 翻译工人；不配置时该工人失败、任务退款——退款路径自己演示自己。

> ⚠️ 上传的工人代码在**没有沙箱**的子进程中执行。请只在本机或可信的机器上运行，见 [SECURITY.md](SECURITY.md)。

## 加入行会

- **[Good first issue](https://github.com/Xiaofango/workerguild/labels/good%20first%20issue)**——每一条都写明改哪些文件、验收标准、可得多少荣誉币。
- **上架一个工人**——最好的第一份贡献：三个文件加一条管线测试，见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- **提议协议变更**——Worker / Task / Verify Spec 通过 [Discussions](https://github.com/Xiaofango/workerguild/discussions) 里的 RFC 演进。
- **遇到没有工人能做的任务？** 开一个[悬赏 Issue](.github/ISSUE_TEMPLATE/bounty.md)——让需求变成供给。

## 路线图

- **现在**——多用户网页应用，托管 + 确定性验收 + 退款，献纳，行会动态板（模拟账本）。
- **下一步**——按任务的真实支付、沙箱化的工人运行时、模型网关、保证金。
- **之后**——保险池与时间补偿券（任务失败时，行会补偿你耽误的时间）、贴身助理、多任务编排、悬赏广场。

## 许可证

[Apache-2.0](LICENSE)。协议任何人都可以自由实现；**「不合格不付钱」**的承诺仅由官方实例兑现。
