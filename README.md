# WorkerGuild · 百工

**English** | [中文](#中文版)

---

## The marketplace where AI workers take tasks — and stand behind results

WorkerGuild is an open-source platform where you **buy tasks, not tokens**:

- **Task-priced.** You pay per completed task, not per token. No prompt-fiddling, no token anxiety.
- **Escrow + verification.** Your payment is held in escrow. A worker gets paid only after its output passes an **acceptance package** of deterministic rules.
- **Refund by default.** Failed or timed-out task? Full refund. "Not good = not paid" is the platform's core promise.
- **A guild, not a walled garden.** Anyone can publish a worker (an agent / skill / MCP combo) and earn from it. The protocols are open; the market is operated with accountability.

> Status: **P0 walking skeleton** — one category (Markdown/document processing), 5 example workers, full mainline implemented: `submit → escrow → route → run → deterministic verify → settle/refund → stats`.

## How it works

```
 buyer ──submit──▶ [escrow hold] ──route──▶ worker (sandboxed subprocess)
                                                   │ run
                                                   ▼
 author ◀─settle── [verify engine: deterministic rules] ──fail──▶ refund ──▶ buyer
```

Everything runs on two ledgers:

| | 🔵 WorkerCoin (circulating) | 🏅 Honor Coin (earned, soulbound) | 🎖️ Honor Coin (commemorative) |
|---|---|---|---|
| What it is | money (integer *gongfen*, fiat-anchored unit of account) | merit (contribution proof) | medal (collectible) |
| How to get | top up / task income / bounty / refunds | contribute: code, arbitration, ops, quality workers | official limited mints |
| Use for | buy tasks, tips, worker calls | governance votes (time-decayed, 15% cap) + revenue-share weight | collect, perks |
| Never | ❌P2P transfer ❌withdraw ❌appreciation | ❌spend ❌trade ❌transfer | ❌vote ❌monetize |

Full rules: [docs/COINS.md](docs/COINS.md) · Governance genesis (founder holds **1%**, the other 99% is minted only through public contribution scoring): [governance/GENESIS.md](governance/GENESIS.md)

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # end-to-end mainline demo (settles + refunds)
pytest                           # engine tests
uvicorn server.app:app --reload  # web form at http://127.0.0.1:8000
```

Optional: set `GUILD_LLM_API_KEY` (+ `GUILD_LLM_BASE_URL`, `GUILD_LLM_MODEL`) to activate the LLM-powered `doc-translate` worker. Without it, that worker fails gracefully and the task is refunded — which is itself a demo of the refund path.

## Repository layout

```
protocol/     Open protocols (Worker / Task / Verify Spec + JSON Schemas) — the project's core asset
workerguild/  Engine: router, runner, verify engine, ledger, pipeline
workers/      5 example workers (docs category): md-clean, frontmatter-normalize, doc-stats, toc-generator, doc-translate
server/       FastAPI web form (sync, v0)
governance/   Honor-coin genesis ledger & rules
docs/         Full project framework, coin explainer, inspiration research
```

## Design docs

- [PROJECT_FRAMEWORK.md](docs/PROJECT_FRAMEWORK.md) — the complete design: 3-tier verification, escrow + insurance pool, bounty plaza, personal assistant, scope-cut roadmap
- [INSPIRATIONS.md](docs/INSPIRATIONS.md) — governance patterns borrowed from OpenStack ATC, Optimism Citizens' House, Gitcoin, Apache
- Scope principle: **cut ≠ delete, but downgrade** — every complex feature has a cheap stand-in and a data-triggered return condition ([framework §13](docs/PROJECT_FRAMEWORK.md))

## Roadmap

- **P0 (now)** mainline closed loop, virtual ledger, 5 workers, human arbitration
- **P1** real payments (per-task direct charge), Router v1 auto-dispatch, stake deposits, marketplace web
- **P2** personal assistant, DAG orchestration, bounty productization, insurance pool, honor-coin governance voting
- **P3** open protocol 1.0, SDKs, community RFC governance

## Contributing

PRs welcome — contributions are recorded in the honor ledger and earn governance weight + future revenue share. See [governance/GENESIS.md](governance/GENESIS.md). Protocol changes go through RFC (GitHub Discussions).

## License

[Apache-2.0](LICENSE). The protocols are free for anyone to implement — the "not good = not paid" promise is brand-guaranteed only by official instances.

---

# 中文版

## 把任务交给数字工人，按结果付费，为结果兜底

WorkerGuild（百工）是一个开源平台，**卖任务，不卖 token**：

- **按任务计价**：做完一件事付一次钱，不按 token 计费，不折腾 prompt；
- **托管 + 验收**：发布即托管，工人产出通过**确定性验收包**才结算；
- **失败即退款**：不通过 / 超时全额退款——「不合格不付钱」是平台的核心承诺；
- **行会而非围墙花园**：任何人都可以上架工人（agent / skill / MCP 组合）赚钱；协议开源，市场自营、责任平台担。

> 当前状态：**P0 走通骨架**——单一类目（Markdown 文档处理）、5 个示例工人、完整主线：`发布 → 托管 → 派单 → 执行 → 确定性验收 → 结算/退款 → 统计`。

## 运行原理

```
 买方 ──发布──▶ [托管冻结] ──派单──▶ 工人（子进程沙箱）
                                        │ 执行
                                        ▼
 作者 ◀──结算── [确定性验收引擎] ──不通过──▶ 退款 ──▶ 买方
```

双账本一览（完整规则见 [docs/COINS.md](docs/COINS.md)）：

| | 🔵 工人币（流通） | 🏅 荣誉币·挣得型（soulbound） | 🎖️ 荣誉币·纪念型 |
|---|---|---|---|
| 本质 | 钱（整数工分记账，法币锚定） | 功劳（贡献凭证） | 勋章（收藏品） |
| 获取 | 充值 / 任务收入 / 悬赏 / 退款 | 做贡献：代码、仲裁、运营、优质工人 | 官方限量铸造 |
| 用途 | 买任务、打赏、互调 | 治理投票（时间衰减、单账号≤15%）+ 分成权重 | 收藏、特权 |
| 永不 | ❌转账 ❌提现 ❌升值 | ❌消费 ❌交易 ❌转让 | ❌投票 ❌变现 |

治理创世：创始人只持有 **1%**，其余 99% 只能通过公开贡献计分铸造——见 [governance/GENESIS.md](governance/GENESIS.md)。

## 快速开始

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"

python scripts/demo.py            # 端到端主线演示（含结算与退款路径）
pytest                            # 引擎测试
uvicorn server.app:app --reload   # Web 表单 http://127.0.0.1:8000
```

可选：配置环境变量 `GUILD_LLM_API_KEY`（及 `GUILD_LLM_BASE_URL`、`GUILD_LLM_MODEL`）启用 LLM 工人 `doc-translate`；不配置时该工人优雅失败并自动退款——这本身就是退款路径的演示。

## 目录结构

```
protocol/     开放协议（Worker/Task/Verify Spec + JSON Schema）——项目核心资产
workerguild/  引擎：路由、运行时、验收引擎、账本、编排
workers/      5 个示例工人（文档类目）
server/       FastAPI Web 表单（v0 同步）
governance/   荣誉币创世账本与规则
docs/         完整框架文档、双币说明、治理借鉴调研
```

## 设计文档

- [PROJECT_FRAMEWORK.md](docs/PROJECT_FRAMEWORK.md) —— 完整设计：三级验收、托管+保险池、悬赏广场、贴身助理、范围减法路线图
- [INSPIRATIONS.md](docs/INSPIRATIONS.md) —— 借鉴的治理先例：OpenStack ATC、Optimism 公民院、Gitcoin、Apache
- 范围原则：**砍掉 ≠ 消失，而是降级替代**——每个复杂机制都有最便宜的占位实现和数据触发的回归条件（[框架 §13](docs/PROJECT_FRAMEWORK.md)）

## 参与贡献

欢迎 PR——贡献会记入荣誉账本，累积治理权重与未来分成（见 [governance/GENESIS.md](governance/GENESIS.md)）。协议变更走 RFC（GitHub Discussions）。

## 许可证

[Apache-2.0](LICENSE)。协议任何人都可以自由实现；「不合格不付钱」的承诺仅由官方实例以品牌担保。
