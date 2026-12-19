# EVIDENCE — KIT-ONBOARD-027A

Branch `feat/kit-027-s7-onboard` from `master` at `cc0ebfe`. Uncommitted until David publishes; gate runs used a scratch commit in a throwaway copy.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh onboard` → o01–o03 (`cmd` runs `scripts/onboard.sh detect`) | 0 | brownfield repo: `- **Default branch:** main`, `- node (\`package.json\`)`, `- npm (\`package-lock.json\`)`, `\| test \| \`sh scripts/test.sh\` \| \`package.json:4\` \|`, `\| ci \| \`npm test\` \| \`.github/workflows/ci.yml:8\` \|`, colocated layout, CONTRIBUTING/CLAUDE/.eslintrc listed; Go repo detected with `make test` from `Makefile:1`; empty repo: "Nothing detected … (O1 gate)", no stack guessed | cc0ebfe | 2026-12-19T14:24:37Z | Pass | RED first |
| AC-2 | `bash tests/run.sh onboard` → o04, o05 | 0 | green: `baseline: \`sh scripts/test.sh\` exited 0`, Exit/SHA/UTC and last lines recorded; red: `exited 1 (recorded as it is, not fixed)`, script still exits 0 | cc0ebfe | 2026-12-19T14:24:37Z | Pass | D4 |
| AC-3 | `bash tests/run.sh onboard` → a01–a05 | 0 | `PASS  as-is ERD sources (ERD-ASIS: 2 rules, all quoted from their sources)`; invented quote → `CON-2: the quote is not in CLAUDE.md`; missing source and empty quote fail by CON-n; a quote wrapped across lines in the source matches | cc0ebfe | 2026-12-19T14:24:37Z | Pass | D3 |
| AC-4 | `bash tests/run.sh onboard` → p01, d01–d04 | 0 | colocated specs with `roots: src`: `PASS  test layout (repo roots from AGENTS.md: src)` and `PASS  divergences recorded (roots)`; no Divergences row → `overrides roots, but ERD-ASIS has no Divergences row for it`; no as-is ERD → silent | cc0ebfe | 2026-12-19T14:24:37Z | Pass | CON-12 |
| AC-5 | `bash tests/run.sh onboard` → c01–c03 | 0 | `non-overridable: proof tests (CON-13): the AGENTS.md Tests block may not set 'proof'`; evidence and gate-mode likewise; exit 1 | cc0ebfe | 2026-12-19T14:24:37Z | Pass | CON-13 |
| AC-6 | `bash tests/run.sh onboard` → g01–g07 | 0 | report-only: every FAIL printed, `harness verify: REPORT-ONLY: 1 failure(s), …`, exit 0; blocking: exit 1; blocking → report-only: `FAIL  gate mode: blocking at base, report-only here …`, exit 1 even under report-only; report-only → blocking passes; no line = blocking | cc0ebfe | 2026-12-19T14:24:37Z | Pass | D2; amendment 2 |
| AC-7 | read `skills/harness-onboard/SKILL.md`, `templates/ERD_ASIS.md`, `templates/DETECTED.md`, `templates/AGENTS.md`, `templates/STATE.md`, README | 0 | O1–O3 and O6 each end at a human gate; templates exist; AGENTS template points at ERD-ASIS and check 24; STATE template has `Gate mode: report-only`; README flow starts with ONBOARD | cc0ebfe | 2026-12-19T14:30Z | Pass | |
| AC-8 | `bash tests/run.sh` (sh, dash, `bash --posix`, symlinked TMPDIR); self-test; shellcheck; `./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove` | 0 · 1 · 0 · 0 | 208/208 each; self-test exits 1; shellcheck clean; strict gate green, 0 skipped | cc0ebfe | 2026-12-19T14:34:11Z | Pass (local) | **macOS CI job confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T14:24:19Z, clean checkout of `cc0ebfe`: 183/183.
- **RED** 2026-12-19T14:22:20Z: `bash tests/run.sh onboard` against the unchanged gate, exit 1, 4/25 (guards); no SETUP-ERROR. a04, d01, d02 fixed (amendment 1) and re-run RED against the `cc0ebfe` gate at 14:24Z.
- **GREEN** 2026-12-19T14:34:11Z: 208/208 (183 + 25).

## Changed tests

| Test | Change | Why |
|---|---|---|

## Log

- **Ledger**: KIT-WORKFLOW-003A2b recorded PASS (David, "yes"; merge `cc0ebfe`) and archived; `KIT-ONBOARD-027` split into 027A (this) and 027B (D1).
- **`scripts/harness_onboard.py`** (new): `detect` (stacks, lockfiles, package.json scripts / Makefile targets / CI `run:` lines with file:line, test layout, convention sources; "Nothing detected" when empty), `baseline` (runs the confirmed command once; records exit, SHA, UTC, last 20 lines; always exits 0), `asis` (check 23: CON-n rows quote text found in their source, whitespace- and case-normalised), `diverge` (check 24: every Tests-block override has a Divergences row with a source), `mode` and `modecheck` (O6: report-only → blocking only; `BLOCK` on a relaxation).
- **`scripts/onboard.sh`** (new): `detect` and `baseline "<command>"`, state in `$HARNESS_DIR` or `docs/harness`.
- **`scripts/harness_tests.py`**: Tests block may not set `proof`, `evidence`, `red`, `amendments`, `pass`, `gate-mode` (CON-13).
- **`scripts/verify-harness.sh`**: checks 23 and 24; gate mode read from STATE.md; report-only summary exits 0 unless a `BLOCK` failure; `blocks` counter.
- **Skill and templates**: `harness-onboard` SKILL rewritten as stages O1–O3, scaffold, O6, verify, each with a human gate; `ERD_ASIS.md`, `DETECTED.md` new; AGENTS and STATE templates updated; README flow starts at ONBOARD; `setup-harness-kit.sh` prints the next step.
- **Fixtures**: 25 under `tests/fixtures/onboard/`; helpers `bf_repo`, `asis_erd`, `gate_mode` in `tests/lib.sh`.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F16 | Low | Fixture suite run time (208 cases, a full gate run each; ~9 min per shell here) | still open; slice 8 |
| F2 | Medium | Check 1 accepts prose as a runnable `verify` (`known-weak/f2`) | still open |

## Decisions taken in EXECUTE

Amendments 1–3 in the contract.
