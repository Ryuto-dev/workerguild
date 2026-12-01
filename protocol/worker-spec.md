# Worker Spec（工人描述协议）v0

一个「工人」= 面向一类任务的完整解决方案：**编排逻辑 + 验收包 + 计价 + SLA**。

## 目录契约

```
workers/<worker_id>/
├── worker.yaml   # 本协议：能力声明与计价
├── verify.yaml   # Verify Spec：该工人的验收包（确定性规则）
└── run.py        # 运行时入口（v0 唯一 runtime: python）
```

## 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `worker_id` | string | ✅ | 全局唯一，`[a-z0-9-]` |
| `version` | string | ✅ | semver |
| `display_name` | string | — | 展示名（中文可） |
| `display_name_en` | string | — | 英文展示名：界面语言非中文时优先使用 |
| `description` | string | — | 一句话说明做什么、不做什么 |
| `capabilities` | string[] | ✅ | 能力标签，供路由匹配 |
| `runtime` | string | ✅ | v0 仅 `python` |
| `entry` | string | ✅ | 入口文件，读取 stdin JSON，stdout 输出 JSON |
| `pricing.per_task` | int | ✅ | 按次计价，单位**工分**（整数，1 工人币 = 10⁶ 工分） |
| `sla.timeout_s` | int | ✅ | 超时秒数，超时即失败退款 |
| `verify` | string | ✅ | 验收包文件名（相对本目录） |
| `author` | string | ✅ | 作者标识，结算入 `author:<author>` 账户 |
| `requires_model` | string | — | 宣言：所需模型（如 `openai:gpt-4o-mini`），P1 模型网关的派单输入 |
| `claimed_success_rate` | number | — | 宣言：预估成功率 0–1。只作已验收工人的派单先验，跑单越多实绩权重越大 |
| `verified` | bool | ✅* | 是否已验收。**缺省为 `false`（fail-closed）**：未验收的工人不进入自动派单，只能接人工指名的任务；由维护者用 `scripts/verify_worker.py` 验收。内置工人显式声明 `verified: true` |

## 运行时契约

工人进程收到 stdin JSON：

```json
{"task_id": "T-...", "worker_id": "md-clean", "input": {"content": "...", "options": {}}}
```

必须在 `sla.timeout_s` 内以退出码 0 输出：

```json
{"ok": true, "output": {"content": "..."}, "metrics": {"changed": true}}
```

失败时：`{"ok": false, "error": "原因"}`。`output` 为字符串（文本产物）或对象（结构化产物）。

## 后置字段（P1+）

`stake_tier`（保证金档位）、`deps`（互调依赖声明）、`acceptance_override`（任务级验收覆盖）。

## 示例

见 [schemas/worker.schema.json](schemas/worker.schema.json) 与 [workers/md-clean/worker.yaml](../workers/md-clean/worker.yaml)。
