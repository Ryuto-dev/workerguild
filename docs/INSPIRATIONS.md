# 灵感来源：成熟社区的机制与我们的对应设计

> 调研开源基金会与协议社区的治理实践：验证我们的设计、找出可引入的升级件。治理用被验证过的轮子，是工程上的正确决策，不是缺乏原创。

## 一、已验证：我们的设计有先例背书

| 先例 | 他们的做法 | 我们的对应设计 | 状态 |
|---|---|---|---|
| **OpenStack ATC** | 近期时间窗口内有代码合并，自动获得选民资格（Active Technical Contributor），技术委员会由 ATC 每 6 个月重选——功劳会"过期" | 「贡献 = 投票权」+ 票权时间衰减 | 已采用（框架 §10.1） |
| **Optimism Citizens' House** | 公民身份为不可转让的 soulbound 凭证，防 plutocracy 与 sybil；负责回顾性公共品资助（RetroPGF） | 挣得型荣誉币 soulbound，唯一带票权；纪念型可赠予但无票权 | 已采用（框架 §10.1） |
| **Apache 软件基金会** | 晋升阶梯：贡献者 → Committer → PMC，用持续功劳换取治理权力 | 维护者 / 评审会晋升路径 + 荣誉币档位 | 部分采用，门槛待明文化 |
| **CNCF** | 项目成熟度阶梯：Sandbox → Incubating → Graduated | 工人信任分级（保证金档位 + 声誉分层） | 已有等价物（框架 §4.5） |
| **Gitcoin → Allo / Grants Stack** | 从自己运营资助轮，演化为开放的资金分配协议，社区自跑轮次 | 「协议开源、人人可实现；市场自营、责任平台担」同构 | 已采用（框架 §10） |

## 二、待引入：弥补不足的升级件（数据触发，不急于上）

| 机制 | 来源 | 弥补我们什么不足 | 引入时机 |
|---|---|---|---|
| **模型网关池化路由** | yetone/magpie（42.7k★） | 待决策 #8（工人推理成本记账）：本地网关把多个模型订阅池化后按需路由给编码 agent——验证了「平台模型网关统一路由 + 从收益净额代扣」是用户已习惯的形态，`requires_model` 宣言正好是其派单输入 | P1 模型网关设计时 |
| **Agent 维护者助理** | apache/magpie | 贡献计分与 PR 评审的人力成本：agent 分诊 issue/PR、评审代码、指导贡献者；同时「提交 PR 的工人」是我们的天然工人类型——交付物是补丁，验收包 = 测试通过 + CI 绿（100% 确定性可验收），直击单位经济痛点 | P2 治理渐进阶段；PR 工人类目可提前至 P1 类目扩张 |
| **回顾性资助 RetroPGF** | Optimism Citizens' House | 分成池只按「过程贡献」计分，不认「成果影响」——可加年度回顾轮：已产生真实交易量/口碑的公共工人与工具，事后大额奖励 | 分成池稳定运行一年后试点 |
| **二次方配资** | Gitcoin 二次方资助 | 悬赏的平台配资目前官方拍板；改为二次方匹配——获得多人小额支持的悬赏拿到超比例配资，防大户垄断需求话语权 | 悬赏产品化时（P2） |
| **晋升阶梯明文化** | Apache Way | 贡献者成长路径目前是隐式的；写明「贡献者 → 维护者 → 评审会」的量化门槛与荣誉币档位 | P1 治理文档 |
| **财政托管** | Open Collective | 法币收款主体的过渡方案：成熟前以托管模式接受赞助与捐赠，省合规成本 | 需要接受外部资助时评估 |
| 两院制（一人一票院） | Optimism 双院 | 若荣誉币加权院未来出现精英化 / 鲸鱼争议，增设「公民院」与其制衡 | 争议实际出现再议 |

## 三、我们真正原创的部分（别妄自菲薄）

治理与激励借了成熟玩法，恰好降低了试错风险；而**「按任务收费 + 托管验收 + 有限责任赔付的 AI 工人市场」这个交易结构没有先例**——原创性在市场结构，不在治理结构。

## 参考来源

- [The Future of Optimism Governance](https://optimism.io/blog/the-future-of-optimism-governance) · [Introducing the Optimism Collective](https://optimism.io/blog/introducing-the-optimism-collective)
- [OpenStack Governance](https://governance.openstack.org) · [TC 选举规则](https://governance.openstack.org/election) · [History of OpenStack Governance (ttx.re)](https://ttx.re/history-of-openstack-governance)
- [Gitcoin Grants Stack (GitHub)](https://github.com/gitcoinco/grants-stack)
- [yetone/magpie](https://github.com/yetone/magpie) · [apache/magpie](https://github.com/apache/magpie)
