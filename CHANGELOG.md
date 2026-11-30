# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/) · Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- Payout calculator (`workerguild/payout.py` + `scripts/calc_payout.py`): distributes a revenue-share pool over
  the honor ledger by time-decayed weights; integer gongfen with largest-remainder conservation.
  Clarified design rule: the 15% single-account cap constrains **voting** weight only, not payout shares.
  Compute-only — real payouts (P1) = this calculation + human approval + licensed payment rails.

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
