# Task Spec（任务单协议）v0

任务单是交易的对象：**写得出验收标准的任务才享受「不合格不付钱」**（保赔模式）。

## 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `task_id` | string | ✅ | `T-YYYYMMDD-xxxxxx` |
| `goal` | string | ✅ | 目标描述 |
| `worker_id` | string\|null | ✅ | `null` = 自动派单（Router）；指定 = 指名复购 |
| `input.content` | string | ✅ | 任务正文 / 文件内容 |
| `input.options` | object | — | 工人自定义参数（如翻译方向、术语表） |
| `budget_gongfen` | int | ✅ | 托管金额（工分）。发布即从买方账户**托管**，验收通过才结算 |
| `deadline_s` | int | ✅ | 整单时限 |
| `tags` | string[] | 自动派单时必填 | 任务类型（能力标签），按工人的 `capabilities` 筛选候选。不筛选的话派单只会挑「最便宜且没失败过」的工人，与任务是什么无关 |

## 状态机

```
CREATED → ESCROWED → ROUTED → RUNNING → VERIFYING → SETTLED
                                              └──────→ REFUNDED（验收不通过 / 执行失败 / 超时）
```

## 验收来源

v0：验收包**跟随工人**（`worker.yaml` 的 `verify` 字段指向 Verify Spec 文件）。
P1 引入任务级验收覆盖（买家可附加更严规则）。

## 关键原则

1. **托管先于执行**：钱先冻结，跑完按验收结果结算或退款；
2. **有限责任**：失败赔付 = 退回托管金额，不做超出任务价的赔付（框架 §4.4）；
3. **写不出验收标准的任务**只能走「尽力而为模式」（不保赔，P1 引入显式标记）。

## 示例

```json
{
  "task_id": "T-20261130-ab12cd",
  "goal": "清理这份 Markdown 的格式",
  "worker_id": null,
  "input": {"content": "# Demo  \n##  intro\n", "options": {}},
  "budget_gongfen": 2000000,
  "deadline_s": 60,
  "tags": ["markdown", "formatting"]
}
```
