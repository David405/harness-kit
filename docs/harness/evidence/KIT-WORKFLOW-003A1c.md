# EVIDENCE — KIT-WORKFLOW-003A1c

Branch `feat/kit-027-s1c-evidence` from `master` at `8b2de03`. Uncommitted until David publishes; gate runs used a scratch commit in a throwaway copy (checks 7 and 1b compare commits). This file is in the format it introduces, and check 15 holds it to that format.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `grep -c '^## Log' skills/sprint-contract/templates/EVIDENCE.md`; read README | 0 | template has the Criteria columns and a Log section; README: "The evidence file is the work log" | 8b2de03 | 2026-12-19T10:14:36Z | Pass | |
| AC-2 | `bash tests/run.sh evidence` → e01–e08, e11 | 0 | e01 `PASS  evidence (2 criteria, 2 rows)`; e02–e08 and e11 exit 1, each FAIL line names the problem (no file, no row, extra row, Fail, Waived without note, bad SHA, bad UTC, duplicate) | 8b2de03 | 2026-12-19T10:14:36Z | Pass | RED first |
| AC-3 | `bash tests/run.sh evidence` → e09, e10 | 0 | `SKIP  evidence (FX-001 is FAIL: work in progress)`; `SKIP  evidence (pre-2.7 contract: no criteria block)` | 8b2de03 | 2026-12-19T10:14:36Z | Pass | CON-5 |
| AC-4 | `bash tests/run.sh evidence` → r01–r07, r10, r11 | 0 | complete PASS passes; no mergeSha, missing review, non-PASS in archive, bad JSON fail; pre-2.7 at base passes, added since base fails, allowed in the adopting PR, not with an unresolvable base | 8b2de03 | 2026-12-19T10:14:36Z | Pass | amendments 1, 2 |
| AC-5 | `bash tests/run.sh evidence` → r08, r09, z04 | 0 | v2.6 ledger skips; inbox sees archived PASS (`inbox references work already PASS: FX-009`); PASS in the active ledger → `WARN  size: active ledger holds PASS entries …` | 8b2de03 | 2026-12-19T10:14:36Z | Pass | check 2 needs no archive: PENDING_REVIEW is never archived |
| AC-6 | `bash tests/run.sh evidence` → s01–s04 | 0 | 79-day-old PENDING_REVIEW → `WARN  stale review: FX-001 merged 2026-10-01 …`; FAIL under `--strict`; fresh passes; undeclared skips | 8b2de03 | 2026-12-19T10:14:36Z | Pass | D1 |
| AC-7 | `bash tests/run.sh evidence` → z01, z02, z03, z05 | 0 | `WARN  size: AGENTS.md is 11 lines, budget 5`; FAIL under `--strict`; within budget passes; undeclared skips with the reason | 8b2de03 | 2026-12-19T10:14:36Z | Pass | D1 |
| AC-8 | `bash tests/run.sh evidence` → v01–v05; `.github/workflows/harness.yml` | 0 | `FAIL  verify command for FX-001 (test -f no-such-file) exited 1`; `PASS … (test -d .) exited 0`; without the flag nothing runs; a verify command that reruns the gate on the same repo doesn't recurse (v04), and the guard doesn't leak into other repos (v05); CI step passes `--run-verify` | 8b2de03 | 2026-12-19T10:14:36Z | Pass | D4; CI run on the PR confirms |
| AC-9 | `bash tests/run.sh` (sh, dash, `bash --posix`, symlinked TMPDIR); self-test; shellcheck; `./scripts/verify-harness.sh --strict --base origin/master --run-verify` | 0 · 1 · 0 · 0 | 112/112 in each; self-test exits 1; shellcheck clean; checkout@v5; ledger split (7 active, 30 archived, 27 pre-2.7); strict gate green, 0 skipped | 8b2de03 | 2026-12-19T10:24Z | Pass (local) | **macOS CI job (bash 3.2.57) confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T10:03:03Z at `8b2de03`: `bash tests/run.sh` → 76/76.
- **RED** 2026-12-19T10:05:13Z: `bash tests/run.sh evidence` against the `8b2de03` gate, exit 1, 1/32 (the pass is the guard `v03-no-flag-no-run`); no SETUP-ERROR; `--run-verify` was an unknown argument. `r10`, `r11`, `v04`, `v05` added later, each failed against a copy of the `8b2de03` gate first.
- **GREEN** 2026-12-19T10:22Z: 112/112 (76 earlier unchanged + 36 new).
- **`--run-verify` on the kit itself** (first strict run, 10:16Z) failed: 32/34. The recursion guard was a bare flag in the environment, inherited by the fixtures that test `--run-verify`, so v01/v02 silently didn't run their command. Fixed by scoping the guard to the repo being verified; `v05` failed with the old guard and passes with the new; `v04` covers the recursion itself.

## Log

- **Evidence template** `skills/sprint-contract/templates/EVIDENCE.md`: Criteria table (AC, Command / check, Exit, Key result, SHA, UTC, Result, Note), BASELINE/RED/GREEN, Log, Findings. Replaces separate work logs (AC-V3). Verified by AC-1 and by this file passing check 15.
- **`scripts/harness_evidence.py`** (new): `records`, `evidence`, `stale`, `size`, `verify`. Prints `KIND msg` lines; the gate's new `run_ev` reports each, and the new `warn()` turns WARN into FAIL under `--strict`. Table cells are split respecting backticks, so a command with `|` stays in its cell. Writes no bytecode.
- **`scripts/verify-harness.sh`**: `--run-verify` flag; "PASS records" after check 1; check 15 after 14; checks 16, 17 and `--run-verify` before check 10; check 10 also reads the archive. A verify command that runs the gate can't recurse (`HARNESS_RUN_VERIFY`).
- **Kit ledger**: 30 PASS entries moved to `FEATURES.archive.json`; 27 marked `pre-2.7`; KIT-TEST-001 PASS with its fields (David's decision); 7 open features stay in `FEATURES.json`. Verified by `harness_evidence.py records origin/master` → `PASS records (30 in the archive; 27 pre-2.7; archive created in this change)`.
- **Kit `AGENTS.md`** (new): map, commands, `budgets` (stale-days 7, agents-lines 150). 31 lines.
- **Docs**: sprint-contract SKILL (evidence at VERIFY), AGENTS template (`budgets` block, ledger split), REVIEW §0 step 9a (rerun a row), README (checks 15–17, archive, no separate log).
- **CI**: `actions/checkout@v5` in both jobs; the verify step passes `--run-verify`; its comments say what now runs.
- **Fixtures**: 36 under `tests/fixtures/evidence/`; helpers `ev_repo`, `ev_row`, `ev_file`, `archive`, `budgets`, `ev_commit` in `tests/lib.sh`.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F14 | Medium | `--run-verify` recursion guard leaked to nested repos (found by the kit's own `--run-verify`) | fixed here (v04, v05) |
| F12 | Medium | With no archive at base, the adopting PR's own `pre-2.7` markers were rejected | fixed here (amendment 2, r10) |
| F13 | Medium | Under D1 the kit itself declared no budgets, so its `--strict` run could never pass | fixed here (amendment 3) |
| F1, F4, F6 | High/Med | Pre-existing gate bugs | still open: own contracts before slice 3 |

## Decisions taken in EXECUTE

Amendments 1–4 in the contract.
