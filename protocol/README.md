# WorkerGuild 开放协议（v0 草案）

协议是本项目的核心开源资产——**「协议开源，人人可实现；市场自营，责任平台担。」**

| 协议 | 用途 | 文档 | JSON Schema |
|---|---|---|---|
| Worker Spec | 工人如何声明能力、计价、SLA、验收包 | [worker-spec.md](worker-spec.md) | [schemas/worker.schema.json](schemas/worker.schema.json) |
| Task Spec | 任务单结构：目标 / 输入 / 预算 / 验收引用 | [task-spec.md](task-spec.md) | [schemas/task.schema.json](schemas/task.schema.json) |
| Verify Spec | 验收标准 DSL：确定性规则集 | [verify-spec.md](verify-spec.md) | [schemas/verify.schema.json](schemas/verify.schema.json) |

后置协议（按 [docs/PROJECT_FRAMEWORK.md §13](../docs/PROJECT_FRAMEWORK.md) 数据门控引入）：

- **Settlement Events**（结算事件流：托管 / 分账 / 罚没 / 赔付）——P1 真实支付时定稿
- **Memory / Context Spec**（用户记忆格式与可携带性）——P2 随贴身助理引入

## v0 范围（确定性子集）

按「范围减法」原则，v0 只包含可被机器确定性判定的部分：

- 验收只有确定性规则，**没有 LLM 裁判**（P2 渐进引入）；
- 没有互调、悬赏、DAG 编排（各自有降级替代，见框架 §13.3）。

## 兼容性承诺

- 所有 Schema 遵循 semver；破坏性变更必须走 RFC（GitHub Discussions）；
- 规则引擎对**未知规则判不通过**（fail-closed），保证新规则在旧实现上不会静默放行。
