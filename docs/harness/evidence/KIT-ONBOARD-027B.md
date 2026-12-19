# EVIDENCE — KIT-ONBOARD-027B

Branch `feat/kit-027-s7b-ledger` from `master` at `bc0fe5a`. Uncommitted until David publishes; gate runs used a scratch commit in a throwaway copy.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh onboard-ledger` → t01–t04 (`cmd` runs `scripts/onboard.sh triage`) | 0 | stuck ledger: FX-001 `propose PASS` (merged, with evidence), FX-002 `keep PENDING_REVIEW` (contract not on main yet), FX-003 `propose FAIL` (no contract, never merged), FX-004 `needs a look` (merged without evidence); FX-005 listed as the pre-2.7 set; `cksum FEATURES.json` unchanged; empty ledger says so | bc0fe5a | 2026-12-19T15:05Z | Pass | D3 |
| AC-2 | `bash tests/run.sh onboard-ledger` → p01–p03 | 0 | same finding after the code moved down 3 lines: same fp (two separate ledgers compared); whitespace and comments ignored; a different symbol or category gives a different fp | bc0fe5a | 2026-12-19T15:05Z | Pass | p02 was vacuous at RED (no script); passes now on real fps |
| AC-3 | `bash tests/run.sh onboard-ledger` → p04–p07 | 0 | lint input: `fingerprint: 2 new baseline finding(s)`, symbols `refund` and `charge`, `REV-0001`, `"event": "baseline"`; JSON input keeps category and severity; rerun: `0 new, 1 already recorded`, 1 event; bad input → `line 2 is not "path:line[:col]: message" …; nothing recorded`, exit 1, no ledger written | bc0fe5a | 2026-12-19T15:05Z | Pass | D1, D2 |
| AC-4 | `bash tests/run.sh onboard-ledger` → c01–c08 | 0 | `PASS  findings ledger (2 events, 2 findings; append-only since base)`; removed or edited line → `line 1 was removed or changed since base (the ledger is append-only)`; `REV-0002: fp does not match its fields`; `REV-0001 is used for two different fingerprints`; `line 3 is not JSON`; appended passes; no ledger silent | bc0fe5a | 2026-12-19T15:05Z | Pass | D4 |
| AC-5 | read `skills/harness-onboard/SKILL.md`, `templates/LEDGER_TRIAGE.md`, README | 0 | O4 and O5 each end at a human gate; the O5 gate warns that a real bug recorded as baseline is hidden from the daily review; template exists; README flow and text cover triage and fingerprints | bc0fe5a | 2026-12-19T15:05Z | Pass | |
| AC-6 | `bash tests/run.sh` (sh, dash, `bash --posix`, symlinked TMPDIR); self-test; shellcheck; `./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove` | 0 · 1 · 0 · 0 | 227/227 each; self-test exits 1; shellcheck clean; strict gate green, 0 skipped | bc0fe5a | 2026-12-19T15:07:12Z | Pass (local) | **macOS CI job confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T14:58:33Z, clean checkout of `bc0fe5a`: 208/208.
- **RED** 2026-12-19T14:55:52Z: `bash tests/run.sh onboard-ledger` against the unchanged gate, exit 1, 3/19; no SETUP-ERROR; the 3 passes tested nothing yet (one guard, two comparisons of empty outputs).
- **GREEN** 2026-12-19T15:07:12Z: 227/227 (208 + 19); all 19 passed on the first implementation run.

## Changed tests

| Test | Change | Why |
|---|---|---|

## Log

- **Ledger**: KIT-ONBOARD-027A recorded PASS (David, "Yes"; merge `bc0fe5a`) and archived. STATE inbox gains "tag v2.7.0-rc.1 at bc0fe5a" (human-only).
- **`scripts/harness_findings.py`** (new, shared with slice 6): `fp` (fingerprint from a finding on stdin), `fingerprint` (O5: lint `path:line[:col]: message` or findings JSON → `baseline` events; enclosing symbol found by scanning up for function/def/func/fn/class/arrow; ANSI and backslashes normalised; rejects the whole input on any bad line; skips fingerprints already recorded), `check` (check 25: JSON per line, REV-nnnn, fp recomputed from `category|path|symbol|snippet_hash`, no ID reused for another fp, base lines unchanged).
- **`scripts/harness_onboard.py`**: `triage` (O4: facts per open entry from the state folder and `git log` against the default branch; proposals; PASS without proof fields; never writes FEATURES.json).
- **`scripts/onboard.sh`**: `triage`, `fingerprint <input>`.
- **`scripts/verify-harness.sh`**: check 25.
- **Skill and docs**: `harness-onboard` SKILL gains O4 and O5 with human gates (renumbered stages); `templates/LEDGER_TRIAGE.md`; README flow and text.
- **Fixtures**: 19 under `tests/fixtures/onboard-ledger/`; helpers `sl_repo`, `code_file` in `tests/lib.sh`.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F17 | Low | The first p01 draft didn't move the code at all, so it couldn't have caught a line-number dependency | fixed before RED: it now fingerprints before and after inserting three lines, into two ledgers |
| F16 | Low | Fixture suite run time (227 cases) | still open; slice 8 |
| F2 | Medium | Check 1 accepts prose as a runnable `verify` | still open |

## Decisions taken in EXECUTE

Amendments 1–2 in the contract.
