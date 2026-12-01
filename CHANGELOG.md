# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/) · Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Removed
- Two images of unverifiable provenance (`brand/paintings/gallery-*`) and the two example coins that embedded them. The repository only ships assets whose licence can be verified — see [`brand/CREDITS.md`](brand/CREDITS.md). The files remain in git history.

### Added
- The six other language READMEs (fr, ru, ja, es, pt, ko) now carry the full new structure: problem, promise, flow diagram, screenshots, two coins, quickstart, how to join. `tests/test_readmes.py` keeps all eight READMEs on the same skeleton.
- `brand/CREDITS.md`: every non-code asset with its source and licence, and the rule for admitting new ones.

## [0.3.0] - 2026-12-01

### Added
- Payout calculator (`workerguild/payout.py` + `scripts/calc_payout.py`): distributes a revenue-share pool over
  the honor ledger by time-decayed weights; integer gongfen with largest-remainder conservation.
  Clarified design rule: the 15% single-account cap constrains **voting** weight only, not payout shares.
  Compute-only — real payouts (P1) = this calculation + human approval + licensed payment rails.
- **Republican Silver honor coins** (warlord-dollar style): aged-silver patina, reeded edge, beaded rings,
  obverse = *Napoleon Crossing the Alps* (Jacques-Louis David, 1801, public domain; embedded as base64),
  reverse = grain wreath (嘉禾) around the holder's engraved ID. Replaces the retired Pioneer Series coins.
- Brand assets under `brand/`: `napoleon.svg` (painting medallion header mark), `flag.svg` (tricolore étendard
  with Napoleonic bee), `logo.svg` (cockarde & cog), `paintings/napoleon-alps.jpg` (public-domain source).
- French Revolution identity for the web app: parchment & ink palette, engraved serif (Didot/宋体),
  tricolor bars, Article I–IV card numbering; language switcher now trilingual (中文 / EN / FR).
- Maintainer tools: `scripts/verify_worker.py` (admit an uploaded worker into auto-dispatch) and `scripts/bind_honor.py` (bind a honor-ledger holder to a platform account).
- Manifest fields `verified` / `requires_model` / `claimed_success_rate` documented in the Worker Spec and its schema.
- README (en, zh-CN): "Inside the web app" section describing the multi-user platform.
- **Contribution scorecard** ([`governance/CONTRIBUTION_SCORECARD.md`](governance/CONTRIBUTION_SCORECARD.md)): the published table that determines how many honor coins each kind of contribution mints.
- **README rewritten** around the problem and the promise, with real screenshots of the web app (`docs/screenshots/`) and a mermaid flow; the other six language READMEs get the same new headline and a plain "simulated money" status line.
- Worker Spec: optional `display_name_en` (built-in workers carry English display names for non-Chinese UIs); the web UI translates amounts and lanes are capped at eight cards per lane.

### Fixed
- **Header logo was a broken image**: `brand/napoleon.svg` had been committed with an unfilled `{b64}` placeholder instead of the painting data (880 bytes). Rebuilt with the embedded painting; a test now fails on any brand SVG that contains a placeholder or an empty embedded image, and the page references the logo as `?v=3` so browsers drop the cached broken copy.
- **Windows / non-UTF-8 consoles**: the runner pins UTF-8 for the worker's stdin/stdout (`encoding="utf-8"` + `PYTHONIOENCODING`). Previously any task containing text outside the console code page raised `UnicodeEncodeError` on cp1252 systems — this is why every Windows CI job failed.
- **CLI scripts pin the console to UTF-8** (`workerguild.cli.utf8_console`): `scripts/demo.py` crashed with `UnicodeEncodeError` on cp1252 consoles as soon as it printed a Chinese heading.
- **Unverified uploads never auto-dispatched.** A worker that returned its input unchanged and claimed a 99% success rate used to win every auto-dispatched task and get paid. `verified` defaults to `false`; a maintainer admits a worker with `scripts/verify_worker.py`.
- **Auto-dispatch requires a task type.** The form gained a "task type" selector; `/api/tasks` rejects tag-less auto dispatch instead of picking the cheapest worker regardless of the task.
- **Malformed capability tags rejected** and manifests are written with `yaml.safe_dump`. A tag containing a newline used to produce an unparseable `worker.yaml` that made the server unbootable.
- **The registry tolerates broken files**: one bad `worker.yaml` is skipped and reported instead of aborting startup; uploads can no longer shadow built-in workers.
- **Uploads land in `state/uploads/workers/`** (git-ignored) instead of the repository's `workers/` directory.
- **Reserved usernames** (`escrow`, `platform`, `mint`) can no longer be registered — they collided with ledger accounts.
- **Honor coins require an explicit binding.** Registering a username matching a ledger holder no longer displays someone else's honor coins.
- **Insufficient balance returns 400** instead of 500.
- **Funds can no longer get stuck in escrow**: any exception raised after escrow becomes a failed task with a full refund.

### Changed
- CI matrix covers Python 3.10–3.12 (3.9 is no longer available on `ubuntu-latest`); `requires-python` is now `>=3.10`.
- Drift fixes: framework title, `COINS.md` (retired Pioneer series), `CONTRIBUTING.md` test count.

## [0.2.0] - 2026-11-30

### Added
- Multilingual README in 8 languages (en, zh-CN, fr-FR, ru-RU, ja-JP, es-ES, pt-BR, ko-KR)
- Community health files: `CONTRIBUTING.md` (bilingual), `CODE_OF_CONDUCT.md`, `SECURITY.md`
- GitHub community templates: bug report & feature request forms, bounty issue template, PR checklist
- CI: GitHub Actions test matrix (Python 3.9–3.12 × Ubuntu/Windows), Dependabot (pip + actions)
- `Makefile` (`install` / `test` / `demo` / `web`)
- **Pioneer Series honor coins**: SVG coin design system — computing pioneers on the obverse, contributor nickname engraved on the reverse; minting script `scripts/make_honor_coin.py`; founder genesis coin minted (`#000001`)

### Changed
- README.md restructured to canonical open-source layout (badges, language switcher, community section)

## [0.1.0] - 2026-11-30

### Added
- Open protocols: Worker Spec / Task Spec / Verify Spec (deterministic subset) + JSON Schemas, fail-closed rule semantics
- Engine (`workerguild/`): rule router v0, subprocess runner with timeout, deterministic verify engine (10 built-in rules), integer-gongfen virtual ledger with escrow/settle/refund and conservation invariant, mainline pipeline
- 5 example workers (docs category): `md-clean`, `frontmatter-normalize`, `doc-stats`, `toc-generator`, `doc-translate` (optional LLM worker with graceful failure → refund)
- FastAPI web form (sync) + end-to-end demo script
- Governance: honor-coin genesis ledger — founder 1%, remaining 99% contribution-minted only
- Design docs: project framework v0.7, two-coin explainer (COINS.md), governance inspirations (INSPIRATIONS.md)
- Test suite (19 tests), Apache-2.0 license, bilingual README
