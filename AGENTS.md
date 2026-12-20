# AGENTS.md — harness-kit

Instructions for agents working **on the kit itself**. Consumer repos get their own
AGENTS.md from `skills/harness-onboard/templates/AGENTS.md`; this file is not copied.

## Map

- Gate: `scripts/verify-harness.sh` (+ `harness_trace.py`, `harness_tests.py`, `harness_evidence.py`)
- Gate tests: `tests/run.sh` over `tests/fixtures/**`; each check has a passing and a failing case
- Skills: `skills/*/SKILL.md`; rules: `rules/*.mdc`
- Committed harness state: `docs/harness/` (contracts, erd, evidence, reviews, `STATE.md`)
- Ledger: `FEATURES.json` (open work), `FEATURES.archive.json` (PASS)

## How we work here

- **Default branch:** `master`. One feature branch per contract; David confirms the name.
- **Test command:** `bash tests/run.sh`, plus `FIXTURES_DIR=tests/selftest bash tests/run.sh` (must exit 1)
- **Gate:** `./scripts/verify-harness.sh --strict --base origin/master --run-verify`
- **Portability:** must run under macOS `sh` (bash 3.2) and Linux `sh` (dash): no here-document
  holding backticks inside `$( )`; compare paths after resolving links.
- **Tools:** bash, git, grep, sed, python3 only (ERD-KIT-027 CON-4).
- **Review:** each slice is reviewed in fresh context: the executor builds the packet with
  `scripts/review-pack.sh` and launches a subagent given only the packet, which writes
  `docs/harness/reviews/<ID>.md` (David's standing permission, KIT-WORKFLOW-003B D2). Its verdict
  and findings are relayed to David unedited.
- **Publishing:** the executor delivers a patch and a publish script that runs
  `scripts/publish-verify.sh --branch` before its push prompt; David runs it, pushes on `y` and merges.
  After the merge, check what landed with `scripts/publish-verify.sh --merged`. PASS is his.

## Budgets

The kit's own numbers (KIT-WORKFLOW-003 AC-T2, AC-T4). The kit ships none to consumers (CON-2).

```budgets
stale-days: 7
agents-lines: 150
```
