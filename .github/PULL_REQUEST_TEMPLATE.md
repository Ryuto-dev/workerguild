<!-- Titles: conventional prefix, e.g. feat: / fix: / docs: / i18n: -->

## Summary

<!-- What does this PR do, in 1-3 sentences? -->

## Type of change

- [ ] 🛠 New worker
- [ ] ⚖️ New verify rule / acceptance DSL change
- [ ] 🧠 Engine change (router / runner / ledger / pipeline)
- [ ] 📜 Protocol change (requires RFC link)
- [ ] 🌍 Docs / i18n
- [ ] 🔧 Build / CI / chore

## Checklist

- [ ] `pytest` passes locally
- [ ] New worker has all 3 files (`worker.yaml` / `verify.yaml` / `run.py`) + a pipeline test
- [ ] Acceptance package asserts only what the worker promises
- [ ] Verify Spec doc updated if rules changed (fail-closed semantics respected)
- [ ] No real-money logic introduced (simulation period — ledger stays virtual)
- [ ] Breaking protocol changes have an RFC link and semver bump

## Honor ledger

<!-- Optional: suggest the contribution credit entry (what & why). Maintainers confirm minting. -->
