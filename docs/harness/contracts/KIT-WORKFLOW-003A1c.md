# SPRINT CONTRACT — KIT-WORKFLOW-003A1c: done means proven

**Status:** APPROVED 2026-12-19 (David: "proceed", with D1–D4 as proposed; branch `feat/kit-027-s1c-evidence` confirmed). **Kit:** `master` at `8b2de03` (v2.6 + slices 1a, 1b, 2).

## Work-type profile (required)

- [x] `service`: gate checks 15–17 and the check 1 change are code with fixture tests; the template and docs are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh evidence` (and all). Must pass on Linux `sh` (dash) **and** macOS `sh` (bash 3.2): no here-document holding backticks inside `$( )` (F7); paths compared after resolving links (F11).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 1c. Inherits done signals **AC-5** (EVIDENCE.md, check 15), **AC-6** (PASS fields in check 1, stale PENDING_REVIEW check 16), **AC-8** (size budget check 17, active/archive ledger), **AC-9** (the kit's own `verify` fields run). Detailed in KIT-WORKFLOW-003 as AC-V1–V3, AC-T1, AC-T2, AC-T4.
- **Inherited rules:** CON-1 to CON-13. Actively satisfied: **CON-2** (no kit thresholds: see D1), **CON-5** (v2.6 contracts skip with a reason), **CON-6** (fixtures), **CON-7** (PASS stays human: the gate checks its proof, never sets it), **CON-13** (evidence for every claim is not overridable).

## Problem

Today "done" is a claim. A feature reaches PENDING_REVIEW with no machine-readable record of what was run, and PASS can be set with nothing behind it (pandapay-be: 155 PENDING_REVIEW, PASS that nobody can trace). R-1 asks for "proof the work that has been done"; R-8 asks for a detailed log after every piece of work; R-9 asks that verification results stay current and traceable across sessions.

## Scope — WILL do

1. **`EVIDENCE.md` template** (`skills/sprint-contract/templates/EVIDENCE.md`), one file per contract at `<state>/evidence/<ID>.md`:
   - `## Criteria`: `| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |`, one row per AC in the contract's `criteria` block. Result is `Pass`, `Fail` or `Waived`; `Waived` needs a reason in Note.
   - `## Log`: the narrative of what changed and how it was verified (R-8). This **is** the "detailed log": one artifact, not two (AC-V3).
   - `## BASELINE / RED / GREEN` and `## Findings`, as the slice 1b and 2 evidence files already have.
2. **Check 15 (evidence)**, for a v2.7 contract whose feature is PENDING_REVIEW (or PASS):
   - the evidence file exists;
   - every AC in the criteria block has exactly one row; no row names an AC the contract lacks;
   - no row says `Fail`; a `Waived` row has a Note;
   - SHA is 7–40 hex; UTC parses as an ISO date or date-time.
   A FAIL-status feature skips check 15 (work in progress). A v2.6 contract skips with the reason (CON-5).
3. **Check 1, PASS fields:** a PASS entry needs `passedAt` (ISO date), `mergeSha` (40 hex) and `reviewRef` (an existing file under `<state>/reviews/`), else check 1 fails. Historical PASS entries are handled by D2.
4. **Ledger split:** `FEATURES.json` holds FAIL and PENDING_REVIEW; PASS entries live in `FEATURES.archive.json` (same schema). Check 1 validates both files. Check 2 and the STATE inbox check read both.
5. **Check 16 (stale PENDING_REVIEW):** a PENDING_REVIEW feature whose contract is already on the default branch, merged more than N days ago, is reported. N comes from the repo (D1). Report only; `--strict` turns it into a failure.
6. **Check 17 (size budget):** AGENTS.md over its declared line budget is reported; a PASS entry left in the active ledger is reported. Report only; `--strict` fails it.
7. **Check 18 is not added.** AC-9 instead: the kit's own open features name commands that run (`bash tests/run.sh <dir>` where `<dir>` exists), checked by a new kit fixture, and kit CI runs the active feature's `verify` command (D4).
8. **Dogfood:** the kit's own ledger is split (D2); this contract's evidence file is the new format and passes check 15 under `--strict`.
9. **Carried along:** `actions/checkout@v4` → `@v5` in `.github/workflows/harness.yml` (Node 20 deprecation notice).
10. **Docs:** sprint-contract SKILL.md (write evidence at VERIFY); REVIEW §0 step 9 (read check 15, spot-check one row by rerunning it); AGENTS template `budgets` block; README (checks 15–17, archive, evidence replaces separate logs).

## Scope — will NOT do (this sprint)

- F1 (check 8 accepts a predicted RED), F4, F6: their own contracts, before slice 3.
- Checking that an evidence row's command really produced its result (rerunning every row): slice 3 (proof base/head) and slice 4 (independent review).
- Triage of pandapay-be's ledger, or any consumer change (CON-10). Its one-time PASS triage happens at ONBOARD (slice 7).
- Moving the kit's AGENTS template under any line budget.

## Target

- **Repo:** `David405/harness-kit`. No consumer repo is touched (CON-10).

## Branch (feature branch — mandatory)

**Proposed:** `feat/kit-027-s1c-evidence`, from `master` at `8b2de03`. Confirmed by David, 2026-12-19.

## Decisions (D1–D5 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | Thresholds for checks 16 and 17 (days stale, AGENTS.md lines) | **Repo-declared only** (CON-2): a `budgets` block in AGENTS.md (`stale-days:`, `agents-lines:`). Undeclared → check skips with the reason; ONBOARD proposes values. The structural part of 17 (PASS in the active ledger) needs no number and always runs | Kit defaults 7 days and 150 lines (KIT-WORKFLOW-003 AC-T2/T4), which would be a second CON-2 exception | Locked (David, 2026-12-19) |
| D2 | The kit's 27 historical PASS entries have no `passedAt`/`mergeSha`/`reviewRef` | Move every PASS to `FEATURES.archive.json` in this PR. Entries without the fields get `"evidence": "pre-2.7"`. Check 1 accepts that marker **only** on IDs that already had it at `--base`, so an agent can't add it later to dodge the rule. A1a, A1b (and KIT-TEST-001 if PASS by then) carry real fields | Backfill merge SHAs from git history for all 27 (slower; review refs don't exist for them) | Locked (David, 2026-12-19) |
| D3 | Evidence is written before the commit exists | `SHA` is the commit the run was made against (the base, for uncommitted work). The gate checks its shape, not that it equals HEAD | Require HEAD's SHA, which forces a second commit after every run | Locked (David, 2026-12-19) |
| D4 | AC-9 "verify fields runnable" | Kit CI runs `verify-harness.sh --run-verify`: the gate runs the active contract's feature `verify` command and fails on non-zero. Opt-in flag, so consumers decide | Kit-only fixture that checks the `tests/run.sh <dir>` exists, with no execution | Locked (David, 2026-12-19) |
| D5 | Check numbering | 15 evidence, 16 stale, 17 size, as in the ERD | — | Locked (ERD) |

## Tests first

### BASELINE
2026-12-19T10:03:03Z: `bash tests/run.sh` at `8b2de03`: **76/76**, before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T10:05:13Z: `bash tests/run.sh evidence`, exit 1, **1/32 passed**, against the unchanged `8b2de03` gate, no SETUP-ERROR. Every check-15, PASS-record, stale, size and run-verify fixture failed on its expectation (expected FAIL line missing and exit 0, or expected PASS/SKIP/WARN line missing); `--run-verify` was an unknown argument (exit 2). The one pass is `v03-no-flag-no-run`, a guard that the gate runs no verify command unasked, which is already true. `r10` and `r11` (amendment 2) failed against a copy of the `8b2de03` gate before passing.

### GREEN
All fixtures pass on Linux and in the macOS CI job; the 76 earlier cases unchanged.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures planned (each check gets a pass and a fail case, CON-6): `evidence-complete` (pass), `missing-evidence`, `missing-row`, `extra-row`, `failing-row`, `waived-without-note`, `bad-sha`, `fail-status-skips`, `pre27-skips`; `pass-without-sha`, `pass-review-missing`, `pass-ok`, `pre27-marker-at-base` (pass), `pre27-marker-added` (fail), `archive-invalid`; `stale-pending` (reported; fails under `--strict`), `fresh-pending`, `stale-undeclared-skips`; `agents-too-long`, `pass-in-active-ledger`, `budget-undeclared-skips`; `run-verify-fails`, `run-verify-passes`.

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/verify-harness.sh` | checks 15–17; check 1 PASS fields and archive; `--run-verify` | [GROUNDED] |
| `scripts/harness_evidence.py` | parsing for checks 1 (PASS fields), 15, 16, 17 | new |
| `tests/fixtures/evidence/**` | fixtures for checks 1, 15–17 and `--run-verify` | new |
| `tests/lib.sh` | evidence and ledger fixture helpers | [GROUNDED] |
| `skills/sprint-contract/templates/EVIDENCE.md` | evidence template | new |
| `skills/sprint-contract/SKILL.md` | evidence at VERIFY | [GROUNDED] |
| `skills/harness-onboard/templates/AGENTS.md` | `budgets` block | [GROUNDED] |
| `skills/harness-review/templates/REVIEW.md` | §0 step 9 reads check 15 | [GROUNDED] |
| `README.md` | checks 15–17; archive; evidence replaces logs | [GROUNDED] |
| `.github/workflows/harness.yml` | checkout v5; `--run-verify` | [GROUNDED] |
| `FEATURES.json` | PASS entries moved out; this feature's status | [GROUNDED] |
| `FEATURES.archive.json` | PASS entries | new |
| `docs/harness/contracts/KIT-WORKFLOW-003A1c.md` | this contract | new |
| `docs/harness/evidence/KIT-WORKFLOW-003A1c.md` | evidence | new |
| `AGENTS.md` | the kit's own budgets block (amendment 3) | new |
| `docs/harness/reviews/KIT-WORKFLOW-003A1c.md` | self-review | new |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#1c | traces: AC-5, R-8 | observable: skills/sprint-contract/templates/EVIDENCE.md has the Criteria table (AC, Command / check, Exit, Key result, SHA, UTC, Result, Note) and a Log section; README says the evidence file is the work log
AC-2 | slice: ERD-KIT-027#1c | traces: AC-5, R-1, CON-13 | observable: fixture evidence-complete passes check 15; missing-evidence, missing-row, extra-row, failing-row, waived-without-note and bad-sha each exit 1 with a FAIL evidence line naming the problem
AC-3 | slice: ERD-KIT-027#1c | traces: AC-5, CON-5 | observable: a FAIL-status feature and a pre-2.7 contract each print SKIP for check 15 with the reason
AC-4 | slice: ERD-KIT-027#1c | traces: AC-6, R-9, CON-7 | observable: PASS without mergeSha, or with a reviewRef that doesn't exist, fails check 1; a complete PASS passes; a pre-2.7 marker present at base passes, one added since base fails
AC-5 | slice: ERD-KIT-027#1c | traces: AC-8, R-9 | observable: PASS entries are read from FEATURES.archive.json by checks 1, 2 and 10; a PASS left in FEATURES.json is reported by check 17 and fails under --strict
AC-6 | slice: ERD-KIT-027#1c | traces: AC-6, R-9, CON-2 | observable: a PENDING_REVIEW merged longer ago than the declared stale-days is reported by check 16 and fails under --strict; a fresh one passes; with no budgets block check 16 skips with the reason
AC-7 | slice: ERD-KIT-027#1c | traces: AC-8, CON-2 | observable: AGENTS.md longer than the declared agents-lines is reported by check 17; with no budgets block that part skips with the reason
AC-8 | slice: ERD-KIT-027#1c | traces: AC-9, R-1 | observable: --run-verify fails when the active feature's verify command exits non-zero and passes when it exits 0; kit CI runs it
AC-9 | slice: ERD-KIT-027#1c | traces: AC-9, CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos job; harness.yml uses actions/checkout@v5; the kit's ledger is split; ./scripts/verify-harness.sh --strict green on the branch, including check 15 on this contract
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (all nine are fixture, grep or gate results)
- [x] BASELINE before the gate edit; RED before EXECUTE
- [ ] http-api / solidity gates: N/A
- [x] Portability: macOS `sh` (F7, F11)

## Edge cases / failure modes

- A contract with ACs added by amendment: check 15 reads the current criteria block, so a new AC needs a new row.
- An AC proven by two commands: one row, both commands in the cell.
- A feature PASSed before its review file is committed: check 1 fails until `reviewRef` exists, which is the intended order.
- Merge date for check 16: the first commit on the default branch that contains the contract file; a squash merge works the same.
- `--run-verify` with a long verify command: CI's job timeout bounds it.

## Threat model

Check 15 proves that a record exists and claims success, not that the claim is true: the agent writes the rows. What it adds is that every criterion has a specific, rerunnable command with an exit code and a SHA, so a reviewer (REVIEW §0 step 9) can rerun one and catch a fabricated row, and `--run-verify` reruns the feature's own command in CI where the agent can't edit the result. The `pre-2.7` marker is the obvious way to dodge check 1; it's frozen to the IDs present at base (D2).

## Blocking questions (gates)

None. Approved with D1–D4 and the branch, 2026-12-19.

## FEATURES.json entry

`KIT-WORKFLOW-003A1c`, verify `bash tests/run.sh evidence`, FAIL → PENDING_REVIEW by the executor when green. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. The PASS-record rule (scope 3) is its own result line, "PASS records", reported after check 1, and runs only for a **v2.7 ledger** (one with `FEATURES.archive.json`); a v2.6 ledger skips with the reason. Same for the ledger half of check 17. Checks 16 and 17 print `WARN` (`--strict` makes it FAIL). Check 16 ignores a PENDING_REVIEW whose contract isn't on the base yet (an open PR) | CON-5: a v2.6 consumer's PASS entries have no fields, and failing them on upgrade would break it | executor, recorded for review |
| 2026-12-19 | 2. The PR that **creates** `FEATURES.archive.json` may add `pre-2.7` markers (they're in its diff); after that they're frozen to the IDs present at base. An unresolvable base never counts as adoption | Found dogfooding: with no archive at base, the kit's own 27 markers would all be "added since base" (fixtures r10, r11) | executor, recorded for review |
| 2026-12-19 | 3. The kit gains a short root `AGENTS.md` (a map, the commands, and a `budgets` block: stale-days 7, agents-lines 150, the numbers from KIT-WORKFLOW-003) | Under D1 the checks need a repo declaration; without one the kit's own `--strict` run would always fail on the skips. The kit is a repo like any other; consumers still get no numbers | executor, recorded for review |
| 2026-12-19 | 5. `--run-verify` sets `HARNESS_RUN_VERIFY` to the repo it is verifying, and skips only a nested run on that same repo; fixtures v04 (no recursion) and v05 (guard doesn't leak) | Found by the kit's own `--run-verify`: the bare flag disabled the v01/v02 fixtures when run inside it | executor, recorded for review |
| 2026-12-19 | 4. KIT-TEST-001 recorded PASS (passedAt 2026-12-19, mergeSha `8b2de03…`, reviewRef its review) and archived with A1a and A1b | David, 2026-12-19: "proceed" to "should I record KIT-TEST-001 as PASS?" | David, 2026-12-19 |
