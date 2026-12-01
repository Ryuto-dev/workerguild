<div align="center">

# WorkerGuild · 百工

**卖任务，不卖 token——为结果兜底的 AI 工人行会。**
*一个行会：全世界的人把经验与能力铸成工人——共建共创。*

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | **简体中文** | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

</div>

---

## 为什么做

今天用大模型 = 烧 token 调 prompt，结果还没有保证。WorkerGuild 把模型反过来：

- **按任务计价，不按 token**：做完一件事付一次钱，成本可预测、面向结果；
- **托管 + 确定性验收**：发布即托管；工人产出通过*确定性验收包*才结算；
- **失败即退款**：不通过 / 超时 → 全额退款。*不合格不付钱。*
- **行会而非围墙花园**：任何人都可以上架工人（agent / skill / MCP 组合）赚钱；协议开源，市场自营、责任平台担。

> 当前状态：**P0 走通骨架**——单一类目（Markdown 文档处理）、5 个示例工人、完整主线：`发布 → 托管 → 派单 → 执行 → 确定性验收 → 结算/退款 → 统计`。

## 运行原理

```
 买方 ──发布──▶ [托管冻结] ──派单──▶ 工人（子进程沙箱）
                                        │ 执行
                                        ▼
 作者 ◀──结算── [确定性验收引擎] ──不通过──▶ 退款 ──▶ 买方
```

双账本驱动整个经济：

| | 🔵 工人币（流通） | 🏅 荣誉币·挣得型（soulbound） | 🎖️ 荣誉币·纪念型 |
|---|---|---|---|
| 本质 | 钱（整数工分，法币锚定） | 功劳（贡献凭证） | 勋章（收藏品） |
| 获取 | 充值 / 任务收入 / 悬赏 / 退款 | 做贡献：代码、仲裁、运营、优质工人 | 官方限量铸造 |
| 用途 | 买任务、打赏 | 治理投票（时间衰减、单账号≤15%）+ 分成权重 | 收藏、特权 |
| 永不 | ❌转账 ❌提现 ❌升值 | ❌消费 ❌交易 ❌转让 | ❌投票 ❌变现 |

完整规则：[docs/COINS.md](docs/COINS.md) · 受表彰的贡献者将获颁**共和银币**——军阀银币章法：正面大卫油画《拿破仑翻越阿尔卑斯山》（1801，公有领域），反面嘉禾环抱、镌刻你的 ID：

![荣誉币 — 共和银币](governance/honor-coins/minted/founder-000001.svg)

铸造你的荣誉币：`python scripts/make_honor_coin.py --nickname "你的ID" --serial 000042` · 设计规范：[governance/honor-coins/](governance/honor-coins/)

## 快速开始

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"

python scripts/demo.py            # 端到端主线演示（含结算与退款路径）
pytest                            # 引擎测试
uvicorn server.app:app --reload   # Web 表单 http://127.0.0.1:8000
```

或用 Make：`make install && make demo && make test`。

可选：配置环境变量 `GUILD_LLM_API_KEY`（及 `GUILD_LLM_BASE_URL`、`GUILD_LLM_MODEL`）启用 LLM 工人 `doc-translate`；不配置时该工人优雅失败并自动退款——这本身就是退款路径的演示。

## 网页应用里有什么

`uvicorn server.app:app` 启动的是一个多用户平台（注册 / 登录；界面三语：中文 · EN · FR）：

- **第一至四条**——公民登记、发布任务、任务历史、带六步流程条的执行结果。
- **第五条 · 献纳**——上传你自己的工人（可执行的 `run.py`）或登记 Skill / MCP，附宣言：能做什么任务、需要什么模型、你预估的成功率。
- **第六条 · 行会动态**——双方共见的进展：平台统计、三泳道任务板、你的工人「实绩 vs 宣言」。

两条规则让市场保持诚实：

- **自动派单按任务类型筛选，且只考虑已验收的工人。** 新上传的工人是「未验收」：只能接人工指名的任务，直到维护者审核（`scripts/verify_worker.py`）。自报的成功率换不来自动派单。
- **钱包显示两种币**——流通工人币（黄铜）与荣誉币（白银）；后者只对维护者显式绑定过的账户显示（`scripts/bind_honor.py`）。

> ⚠️ 上传的工人代码在**没有沙箱**的子进程中执行。v0 只在本机或可信的自托管环境运行——见 [SECURITY.md](SECURITY.md)。

## 目录结构

```
protocol/     开放协议（Worker/Task/Verify Spec + JSON Schema）——项目核心资产
workerguild/  引擎：路由、运行时、验收引擎、账本、编排
workers/      示例工人（文档类目）：md-clean、frontmatter-normalize、doc-stats、toc-generator、doc-translate
server/       FastAPI Web 表单（v0 同步）
governance/   荣誉币创世账本、设计与铸造
docs/         完整框架文档、双币说明、治理借鉴调研
```

## 文档

- [PROJECT_FRAMEWORK.md](docs/PROJECT_FRAMEWORK.md) —— 完整设计：三级验收、托管+保险池、悬赏广场、贴身助理、范围减法路线图
- [COINS.md](docs/COINS.md) —— 一页读懂双币体系
- [INSPIRATIONS.md](docs/INSPIRATIONS.md) —— 借鉴的治理先例：OpenStack ATC、Optimism 公民院、Gitcoin、Apache
- [CHANGELOG.md](CHANGELOG.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md)

## 路线图

- **P0（当前）** 主线闭环、虚拟账本、5 个工人、人工仲裁
- **P1** 真实支付（按任务直付）、Router v1 自动派单、保证金、市场 Web
- **P2** 贴身助理、DAG 编排、悬赏产品化、保险池、荣誉币治理投票
- **P3** 开放协议 1.0、SDK、社区 RFC 治理

## 参与贡献

欢迎 PR——贡献会记入荣誉账本，累积治理权重与未来分成：

- 🛠 **上架一个工人**——最好的第一份贡献，见 [CONTRIBUTING.md](CONTRIBUTING.md)
- ⚖️ **新增验收规则**——扩展确定性验收 DSL
- 🌍 **改进翻译**——八语 README
- 📜 **提议协议变更**——走 [Discussions](https://github.com/Xiaofango/workerguild/discussions) RFC

遇到没有工人能解决的任务？开一个 **[悬赏 Issue](.github/ISSUE_TEMPLATE/bounty.md)**——让需求变成供给。

## 许可证

[Apache-2.0](LICENSE)。协议任何人都可以自由实现；*「不合格不付钱」*的承诺仅由官方实例以品牌担保。
