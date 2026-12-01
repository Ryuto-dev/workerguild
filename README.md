<div align="center">

# WorkerGuild · 百工

**Buy tasks, not tokens — AI workers that stand behind results.**
*A guild where people worldwide turn experience and skill into workers — together.*

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**English** | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | [日本語](README.ja-JP.md) | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

</div>

---

## Why

Using LLMs today means burning tokens on prompt-fiddling, with no guarantee of results. WorkerGuild flips the model:

- **Task-priced, not token-priced.** You pay per completed task. Predictable cost, outcome-oriented.
- **Escrow + deterministic verification.** Payment is held in escrow; a worker is paid only after its output passes an *acceptance package* of deterministic rules.
- **Refund by default.** Failed or timed-out task → full refund. *Not good = not paid.*
- **A guild, not a walled garden.** Anyone can publish a worker (an agent / skill / MCP combo) and earn from it. The protocols are open; the market is operated with accountability.

> Status: **P0 walking skeleton** — one category (Markdown/document processing), 5 example workers, full mainline implemented: `submit → escrow → route → run → deterministic verify → settle/refund → stats`.

## How it works

```
 buyer ──submit──▶ [escrow hold] ──route──▶ worker (sandboxed subprocess)
                                                   │ run
                                                   ▼
 author ◀─settle── [verify engine: deterministic rules] ──fail──▶ refund ──▶ buyer
```

Two ledgers run the economy:

| | 🔵 WorkerCoin (circulating) | 🏅 Honor Coin · Earned (soulbound) | 🎖️ Honor Coin · Commemorative |
|---|---|---|---|
| What it is | money (integer *gongfen*, fiat-anchored) | merit (contribution proof) | medal (collectible) |
| How to get | top up / task income / bounty / refunds | contribute: code, arbitration, ops, quality workers | official limited mints |
| Use for | buy tasks, tips | governance votes (time-decayed, 15% cap) + revenue share | collect, perks |
| Never | ❌P2P transfer ❌withdraw ❌appreciation | ❌spend ❌trade ❌transfer | ❌vote ❌monetize |

Full rules: [docs/COINS.md](docs/COINS.md) · Honored contributors receive **Republican Silver** — warlord-dollar style: *Napoleon Crossing the Alps* (David, 1801, public domain) on the obverse, the holder's ID engraved on the reverse within a grain wreath:

![Honor Coin — Republican Silver](governance/honor-coins/minted/founder-000001.svg)

Mint your own: `python scripts/make_honor_coin.py --nickname "YourID" --serial 000042` · Design: [governance/honor-coins/](governance/honor-coins/)

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # end-to-end mainline demo (settle + refund paths)
pytest                           # engine tests
uvicorn server.app:app --reload  # web form at http://127.0.0.1:8000
```

Or with Make: `make install && make demo && make test`.

Optional: set `GUILD_LLM_API_KEY` (+ `GUILD_LLM_BASE_URL`, `GUILD_LLM_MODEL`) to activate the LLM-powered `doc-translate` worker. Without it, that worker fails gracefully and the task is refunded — itself a demo of the refund path.

## Inside the web app

`uvicorn server.app:app` starts a multi-user platform (register / sign in; trilingual UI: 中文 · EN · FR):

- **Articles I–IV** — citizen registry, task submission, task history, result with a six-step workflow stepper.
- **Article V · Contribute** — upload your own worker (an executable `run.py`) or register a Skill / MCP, with a manifest: what tasks it does, which model it needs, your estimated success rate.
- **Article VI · Guild board** — progress visible to both sides: platform stats, a three-lane task board, and your own workers' actual vs. claimed success rate.

Two rules keep the marketplace honest:

- **Auto-dispatch filters by task type and only considers verified workers.** A newly uploaded worker is *unverified*: it takes manually named tasks only, until a maintainer reviews it (`scripts/verify_worker.py`). A self-reported success rate never buys auto-dispatch.
- **The wallet shows two coins** — circulating WorkerCoins (brass) and honor coins (silver); the latter is shown only for accounts explicitly bound by a maintainer (`scripts/bind_honor.py`).

> ⚠️ Uploaded worker code runs in a subprocess **without a sandbox**. Run v0 on localhost or a trusted self-hosted machine only — see [SECURITY.md](SECURITY.md).

## Repository layout

```
protocol/     Open protocols (Worker / Task / Verify Spec + JSON Schemas) — the project's core asset
workerguild/  Engine: router, runner, verify engine, ledger, pipeline
workers/      Example workers (docs category): md-clean, frontmatter-normalize, doc-stats, toc-generator, doc-translate
server/       FastAPI web form (sync, v0)
governance/   Honor-coin genesis ledger, design & minting
docs/         Full project framework, coin explainer, inspiration research
```

## Documentation

- [PROJECT_FRAMEWORK.md](docs/PROJECT_FRAMEWORK.md) — the complete design: 3-tier verification, escrow + insurance pool, bounty plaza, personal assistant, scope-cut roadmap
- [COINS.md](docs/COINS.md) — the two-coin system in one page
- [INSPIRATIONS.md](docs/INSPIRATIONS.md) — governance patterns borrowed from OpenStack ATC, Optimism Citizens' House, Gitcoin, Apache
- [CHANGELOG.md](CHANGELOG.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md)

## Roadmap

- **P0 (now)** mainline closed loop, virtual ledger, 5 workers, human arbitration
- **P1** real payments (per-task direct charge), Router v1 auto-dispatch, stake deposits, marketplace web
- **P2** personal assistant, DAG orchestration, bounty productization, insurance pool, honor-coin governance voting
- **P3** open protocol 1.0, SDKs, community RFC governance

## Contributing

PRs welcome — and contributions are recorded in the honor ledger, earning governance weight and future revenue share:

- 🛠 **Add a worker** — the best first contribution; see [CONTRIBUTING.md](CONTRIBUTING.md)
- ⚖️ **Add a verify rule** — extend the deterministic acceptance DSL
- 🌍 **Improve a translation** — READMEs in 8 languages
- 📜 **Propose protocol changes** — RFC via [Discussions](https://github.com/Xiaofango/workerguild/discussions)

Found a task no worker can solve? Open a **[Bounty issue](.github/ISSUE_TEMPLATE/bounty.md)** — demand becomes supply.

## License

[Apache-2.0](LICENSE). The protocols are free for anyone to implement — the *"not good = not paid"* promise is brand-guaranteed only by official instances.
