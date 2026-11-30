# Security Policy · 安全策略

**English** | [中文](#中文)

## English

### Reporting a vulnerability

Please **do not open a public issue** for security problems. Use GitHub's
*Report a vulnerability* (private security advisory) on this repository, or
contact a maintainer directly via [Discussions](https://github.com/Xiaofango/workerguild/discussions).

- We aim to acknowledge reports within 72 hours and keep reporters updated.
- Confirmed fixes are credited in the release notes (and yes — security contributions earn honor coins).

### Scope & current status

- **Simulation period**: the ledger is virtual; no real funds flow through this codebase yet. Financial-bug reports are still highly welcome — they harden the design before real payments arrive (P1).
- Worker code executes in a subprocess with a timeout, but **v0 is not a hardened sandbox**. Do not feed untrusted task inputs to a public deployment until the P1 container sandbox lands.
- `doc-translate` sends task content to an external LLM endpoint when `GUILD_LLM_API_KEY` is set — don't enable it for sensitive documents.

## 中文

### 报告漏洞

安全问题请**不要开公开 Issue**。请使用本仓库的「私密安全公告」（*Report a vulnerability*），或在 [Discussions](https://github.com/Xiaofango/workerguild/discussions) 直接联系维护者。

- 我们力争 72 小时内确认收到，并持续向报告者同步进展；
- 确认修复的贡献将在发布说明中致谢（当然，安全贡献同样累积荣誉币）。

### 范围与现状

- **模拟期**：账本是虚拟的，本代码库尚无真实资金流。但资金类 Bug 报告依然非常有价值——它们在 P1 真实支付到来之前加固设计；
- 工人代码在带超时的子进程中执行，但 **v0 不是加固沙箱**。在 P1 容器沙箱落地前，不要向公开部署喂不可信的任务输入；
- 配置 `GUILD_LLM_API_KEY` 后 `doc-translate` 会把任务内容发送到外部 LLM 接口——敏感文档请勿启用。
