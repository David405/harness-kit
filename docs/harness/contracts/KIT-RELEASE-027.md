# SPRINT CONTRACT — KIT-RELEASE-027: release v2.7 (lean)

**Status:** APPROVED 2026-12-20 by David ("proceed"), D1 as proposed. **Kit:** `master` at `ea4d919` (slice 5 merged as #33).

## Work-type profile (required)

- [x] `service`: one end-to-end fixture (code under test is the gate); CHANGELOG and README are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh e2e` (and all). Linux `sh` (dash) and macOS `sh` (bash 3.2).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 8, "Release v2.7". Done signal **AC-18**: "End-to-end dry run: a fixture "assignment" goes through the whole flow, and every gate check runs and passes".
- **Kept lean** (David, 2026-12-20, "proceed with defaults"): no suite-speed work (F16), and slice 6, the daily review (KIT-WORKFLOW-003D, AC-16), is deferred to v2.8. The release notes say so.
- **Requirement:** **R-2**, **R-3**.
- **Rules actively satisfied:** **CON-4**, **CON-6**, **CON-7** (the tag is David's), **CON-9**.

## Scope — WILL do

1. **End-to-end fixture** `tests/fixtures/e2e/`: one repo state that carries an assignment through the whole flow (ERD with a slice, approved contract with criteria, RED recorded, evidence rows, a fresh-context review of the exact tree, findings ledger, a PASS record in the archive for an earlier feature), on which `verify-harness.sh --strict --run-verify --prove` prints no FAIL, WARN or SKIP and "green (0 skipped)". A second case removes the review and must fail on check 26, so the e2e case can't pass vacuously.
2. **CHANGELOG.md** (new): v2.7.0, with a table of the slices and their PRs, with the checks added (14–26), the scripts added, what changed for consumers, and what's deferred (daily review → v2.8; a generic publish script, with the four 003C reviews as its design input; the gate's own Python calls under `-I`; F2 prose verify; F16 suite speed).
3. **Version bump**: README's "Kit v2.6" → "Kit v2.7"; the Upgrade section names what a v2.6 consumer must do (or that nothing is required, if so).
4. **Records**: KIT-WORKFLOW-003C's PASS (after David gives it); REV-0001 and REV-0002 recorded fixed with `harness_findings.py resolve` against slice 5's merged change commit `b738740` (moved here by 003C amendment 5); slice 5 review 5's six Lows recorded in the findings ledger as open (source `review:KIT-WORKFLOW-003C`) and listed in the CHANGELOG as known issues; KIT-WORKFLOW-003D marked deferred (it stays FAIL, out of this release); STATE.md.

## Scope — will NOT do

- Tag or publish a release: David tags `v2.7.0` after merge.
- The daily review, F16, F2.
- Onboarding any product repo (after v2.7, separately).

## Branch

**Confirmed by David 2026-12-20:** `feat/kit-027-s8-release`, from `master` at `ea4d919`.

## Decisions

| # | Topic | Proposal | Status |
|---|---|---|---|
| D1 | KIT-WORKFLOW-003D in the ledger | stays in `FEATURES.json` as FAIL with a "deferred to v2.8" note, so the open work stays visible | Approved (David, 2026-12-20) |

## Tests first

### BASELINE
2026-12-20T14:39:11Z–14:45:21Z, `bash tests/run.sh` at `ea4d919` (only the 003C PASS record changed): exit 0, **296/296**.

### RED (recorded before EXECUTE)
2026-12-20T14:41:22Z: `bash tests/run.sh e2e` with both cases written and no `e2e_repo` helper: each run gave exit 1, **0 of 2 passed**, both stopping at setup. This slice changes no gate code, so the end-to-end case describes behaviour that already exists: it can't fail on an assertion first. `e2e/e02` (the same repo without a review must fail on check 26) is the guard that `e01` doesn't pass vacuously.

### RED for amendment 1
2026-12-20T15:05:02Z: `bash tests/run.sh e2e` with the amendment's expectations and the previous `e2e_repo` (from the last commit): exit 1, 1 of 3 passed. e01 lacked the PASS lines of checks 18, 20, 22, 23, 24, 25 and the proof check, which never ran on the old assignment; e03 exited 0, because the old stub verify command could not fail; e02 passed.

### RED for amendment 2
2026-12-20T15:26:59Z: `bash tests/run.sh e2e` with e01's tightened expectations against the amendment-1 helper: exit 1, 2 of 3 passed; e01 lacked the claims, test layout and test plan lines that now run on real input.

### GREEN
Recorded in the evidence file.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

## Impact map

| Path | Change | Status |
|---|---|---|
| `tests/fixtures/e2e/**` | end-to-end fixtures | new |
| `tests/lib.sh` | e2e helper | [GROUNDED] |
| `CHANGELOG.md` | v2.7.0 notes | new |
| `README.md` | version, upgrade | [GROUNDED] |
| `FEATURES.json` | 003C PASS moved out; release status (003D's deferred note was already at base) | [GROUNDED] |
| `FEATURES.archive.json` | 003C PASS | [GROUNDED] |
| `docs/harness/reviews/findings.events.jsonl` | REV-0001/0002 fixed; REV-0003–0008 open | [GROUNDED] |
| `docs/harness/STATE.md` | current contract | [GROUNDED] |
| `docs/harness/contracts/KIT-RELEASE-027.md` | this contract | new |
| `docs/harness/evidence/KIT-RELEASE-027.md` | evidence | new |
| `docs/harness/reviews/KIT-RELEASE-027.md` | fresh-context review | new |
| `docs/harness/reviews/KIT-RELEASE-027-review1.md` | review 1's record, kept (amendment 1) | new |
| `docs/harness/reviews/KIT-RELEASE-027-review2.md` | review 2's record, kept (amendment 2) | new |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#8 | traces: AC-18, R-2, R-3 | observable: bash tests/run.sh e2e: the end-to-end case prints harness verify: green (0 skipped) under --strict --run-verify --prove with no FAIL, WARN or SKIP line; the case without a review fails on check 26
AC-2 | slice: ERD-KIT-027#8 | traces: AC-18, R-2 | observable: CHANGELOG.md has a v2.7.0 section naming checks 14-26, the new scripts, the consumer upgrade steps, the deferred items and the known issues; README says Kit v2.7; the findings ledger holds REV-0001/0002 fixed at b738740 and the review-5 Lows open, and check 25 passes
AC-3 | slice: ERD-KIT-027#8 | traces: AC-18, CON-4, CON-6 | observable: bash tests/run.sh green under sh, dash, bash --posix and a symlinked TMPDIR; shellcheck clean; the runner self-test exits 1
```

## Blocking questions

1. ~~Approve this contract and D1.~~ Approved 2026-12-20 ("proceed").
2. ~~Confirm branch `feat/kit-027-s8-release`.~~ Confirmed 2026-12-20.

## FEATURES.json entry

`KIT-RELEASE-027`, verify `bash tests/run.sh e2e`. PASS is David's; the tag is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-20 | **Amendment 1 (review 1, verdict changes; no scope change):** the end-to-end assignment now also carries a proof that fails at base and passes at head, an API surface, a deliverables manifest, a findings register, an as-is ERD with a divergence and a findings-ledger entry resolved against the fix, and e01 asserts the PASS line of every check (R1, R2); e03: a failing verify command fails the gate (R10); CHANGELOG corrected (v2.6 contracts are skipped, which `--strict` fails; report-only applies to onboarded repos; checks 18 and 22 run when the contract asks), upgrade steps added, a slice/PR table, and a known issue for PASS records checked on form only (R4, R5, R6, R13); evidence states the ledger lines and why the packet leaves them out, the run timing, and AC-3's macOS part (R3, R8, R9, R11, R12); impact-map row for 003D corrected and the branch recorded as confirmed (R7, R13) | Review 1 | Within the approved scope; David told at relay |
| 2026-12-20 | **Amendment 2 (review 2, verdict changes; no scope change):** the assignment's test plan gets a row for its proof test and the README a claim citing F-1, so checks 19–21's test-plan, layout and claims parts run on real input (R2); AC-2's gate run recorded with its own exit (R1); CHANGELOG: how a v2.6 repo moves its PASS entries, check 17 described correctly, a fixture cited for each behaviour, known issues matching the ledger (R3–R7); evidence carries the ledger lines verbatim and e01's gate output (R8, R10); STATE.md updated (R9) | Review 2 | Within the approved scope; David told at relay |
