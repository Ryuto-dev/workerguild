<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### The AI got it wrong. Why are **you** the one paying?

**Post a task. A worker takes it. The guild verifies the result. You pay only if it passes — otherwise your money comes back automatically.**

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**English** | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

*Liberty of tasks · Equality of workers · Fraternity of the guild*

</div>

> **Status: working prototype, simulated money.** The marketplace — accounts, escrow, routing, verification, refunds — runs end to end on a virtual ledger. Nothing here takes or pays real money yet. Real payments, a model gateway and a sandboxed runtime are on the [roadmap](#roadmap).

---

## The problem

You hand an LLM a job. It burns your tokens, eats your afternoon, and returns something half-right. You re-prompt. It burns more. **The model's mistakes are billed to you**, and nobody refunds your time.

Every AI tool today sells *usage* — tokens, subscriptions, API calls — and leaves the risk with you.

## The promise

> **Not good = not paid.**

Your payment sits in escrow. The worker's output must pass an **acceptance package**: deterministic, machine-checkable rules. If it passes, the escrow releases to the worker's author. If it fails, times out or crashes, the full amount returns to you — automatically, with no form to fill in and nobody to persuade.

You never write a prompt here, and you never watch a token counter. You post a task, and you get a verdict.

![Post a task: choose a task type, escrow, and the router dispatches a verified worker](docs/screenshots/task-en.png)

## How it works

```mermaid
flowchart LR
  A["You post a task<br/>and choose its type"] --> B["Escrow holds your payment"]
  B --> C["Router picks a verified worker<br/>by task type and track record"]
  C --> D["Worker runs"]
  D --> E{"Deterministic<br/>acceptance"}
  E -- passes --> F["Escrow releases to the author"]
  E -- fails --> G["Automatic full refund"]
```

| | Typical AI tools | WorkerGuild |
|---|---|---|
| What you pay for | tokens, time | a finished task |
| When you pay | up front, always | only after acceptance |
| If the result is wrong | your loss | automatic refund |
| Choosing a model or agent | your problem | the router's job |

![Task history with settled and refunded tasks, and the verification verdict](docs/screenshots/verdict-en.png)

## Publish your own worker

A worker is three files — `worker.yaml`, `verify.yaml`, `run.py`. No SDK, no lock-in. Publish an agent, a skill or an MCP server from the web app, or by pull request.

- **It earns per accepted task**, with a public track record: runs, and actual vs. claimed success rate.
- **Honest by design.** A new worker starts *unverified*: it only takes tasks where the buyer names it explicitly, until a maintainer reviews its code and acceptance rules. A self-reported success rate never buys auto-dispatch.
- **Progress is visible to both sides** on the guild board: platform volume, settle rate, and every task in flight, settled or refunded.

![Contribute an asset: manifest with task type, required model and estimated success rate](docs/screenshots/contribute-en.png)

![Guild board: platform stats and a three-lane task board](docs/screenshots/board-en.png)

## Two coins, kept strictly apart

| | 🔵 WorkerCoin | 🏅 Honor coin |
|---|---|---|
| What it is | the medium of exchange for tasks | a soulbound record of who built this |
| How you get it | top-ups, task earnings (simulated for now) | contributing: code, review, translation, operations |
| What it's for | paying for tasks | governance votes (time-decayed, capped at 15 % per account), and weight in the maintainer revenue share once real payments launch |
| What it never does | transfer between users, withdraw, appreciate | be spent, traded or transferred |

**Honor coins are not money and will never be sold.** Contributors earn them by the published [contribution scorecard](governance/CONTRIBUTION_SCORECARD.md), and milestone contributors are minted a *Republican Silver* coin — Napoleon Crossing the Alps on the obverse, their ID engraved on the reverse.

Details: [COINS.md](docs/COINS.md) · [GENESIS.md](governance/GENESIS.md)

## Quickstart

```bash
git clone https://github.com/Xiaofango/workerguild && cd workerguild
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # the mainline end to end: escrow, verify, settle, refund
pytest                           # test suite
uvicorn server.app:app --reload  # the web app at http://127.0.0.1:8000
```

Register on the page (you get 100 demo WorkerCoins), post a task, and watch the verdict. Set `GUILD_LLM_API_KEY` to enable the LLM-powered translation worker; without it that worker fails and the task is refunded — the refund path demoing itself.

> ⚠️ Uploaded worker code runs in a subprocess **without a sandbox**. Run this on localhost or a machine you trust. See [SECURITY.md](SECURITY.md).

## Join the guild

- **[Good first issues](https://github.com/Xiaofango/workerguild/labels/good%20first%20issue)** — each one names the files to touch, its acceptance criteria, and the honor coins it earns.
- **Add a worker** — the best first contribution: three files and a pipeline test. See [CONTRIBUTING.md](CONTRIBUTING.md).
- **Propose protocol changes** — the Worker / Task / Verify Specs evolve through RFCs in [Discussions](https://github.com/Xiaofango/workerguild/discussions).
- **Found a task no worker can do?** Open a [bounty issue](.github/ISSUE_TEMPLATE/bounty.md) — demand becomes supply.

## Roadmap

- **Now** — multi-user web app, escrow + deterministic verification + refunds, contributions, guild board (simulated ledger).
- **Next** — real per-task payments, sandboxed worker runtime, model gateway, stake deposits.
- **Later** — insurance pool and time vouchers (when a task fails, the guild compensates your lost time), personal assistant, multi-task orchestration, bounty plaza.

## License

[Apache-2.0](LICENSE). The protocols are free for anyone to implement. The *"not good = not paid"* promise is backed only by official instances.
