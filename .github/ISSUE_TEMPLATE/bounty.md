---
name: "🪙 Bounty (悬赏)"
description: A task no existing worker can solve — turn demand into supply
labels: ["bounty"]
title: "[Bounty] "
---

<!-- 悬赏看板（P0 降级实现）：任务没人能接 -> 转悬赏 -> 有人来造（交付工人，不是一次性结果）
     见 docs/PROJECT_FRAMEWORK.md §4.10 / §13.3 -->

## 📋 Task description

What needs solving? Be concrete. Attach examples of desired inputs/outputs.

## ✅ Acceptance criteria (deterministic if possible)

The acceptance package decides whether the bounty pays out. Write machine-checkable
rules where possible (formats, test suites, schemas). If it can't be deterministic,
say why and what human review will check.

- [ ] rule 1: ...
- [ ] rule 2: ...

## 💰 Bounty

- **Amount** (WorkerCoin, virtual during simulation): ...
- **Platform match funding requested?**: yes/no
- **Deadline**: ...

## 📦 Deliverable

A **worker** (3-file contract, see CONTRIBUTING.md) — not a one-off result.
It stays listed on the marketplace and keeps earning.

## 🔑 IP template

- [ ] Bounty requester exclusive period
- [ ] Open-source as a public guild worker
- [ ] Author keeps copyright + requester gets perpetual free use

## 🚫 Rules

- Requester and related parties may not claim the bounty.
- Evaluation is sealed and run by the verify engine.
