# EVIDENCE — KIT-WORKFLOW-003B

Branch `feat/kit-027-s4-review` from `master` at `c953fe6`. Committed locally for review (the packet needs a clean tree); never pushed from here. David's publish script makes the real commit.

**Executor:** Claude (Opus 5.5), the session that built this slice.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh review` → k01–k04 (`cmd` runs `scripts/review-pack.sh`) | 0 | packet has `## Contract`, `## Evidence`, `## AGENTS.md`, `## Diff` with the changed line; a gitignored `notes/session.md` (SECRET-TRANSCRIPT) and an unchanged file are absent; prints `Base:` and `Reviewed tree:` equal to `harness_review.py tree --worktree`; adding the record, or appending review findings to the ledger, doesn't change the tree; a dirty working tree is refused (k05); the diff starts at the merge base, so a later master commit isn't in it (k06) | c953fe6 | 2026-12-19T16:17:40Z | Pass | k03 was vacuous at RED |
| AC-2 | `bash tests/run.sh review` → c01–c09, c12–c17, c19–c21, c24–c32 | 0 | fresh and human reviews pass (`PASS  independent review (fresh: …; verdict ship; covers this tree)`); no record, `Context is self …`, `the Reviewer is the Executor (Same agent)`, `the change moved since it was reviewed`, `Verdict is changes: only ship passes`, `open High finding: REV-0001 refund not capped`, `review record lacks: Context, Executor, Base, Reviewed tree` each exit 1; a fixed High passes. After review 1: an unfilled header (`Reviewer is a placeholder`, `Context must be exactly fresh or human`, `Verdict must be exactly …`), an open `Major`, a `### Critical:` heading, `**open**`, `open (will fix)`, an Executor that doesn't match the evidence and a Base that isn't an ancestor each fail; an empty Context is `lacks: Context`, no traceback. After review 2: Base must be the merge base (c24); names match ignoring case, spacing and a final full stop (c25); `Blocker`, `High (security)`, `still open`, `tbd` and a table under `## 13. Findings` block, open Medium/Low don't, and `## High-level summary` is fine (c26–c32) | c953fe6 | 2026-12-19T16:17:40Z | Pass | D1, D3 |
| AC-3 | `bash tests/run.sh review` → b01, c10, c11, c18, c22, c23 | 0 | a PR branch without a record fails under `--strict --run-verify` (the bypass fixture); FAIL status and pre-2.7 skip with the reason; a feature set to PASS with work in the same change fails (c18); work under a contract already PASS at base fails (c22); recording a PASS alone passes (c23); CI runs `--strict` against the PR head | c953fe6 | 2026-12-19T16:17:40Z | Pass | D4 |
| AC-4 | `bash tests/run.sh review` → l01–l04 | 0 | `record: 1 new open finding(s)`, `"source": "review:FX-001"`; review then daily: `0 new …, 1 already recorded (REV-0001)`, 1 event; O5 baseline then review: same ID; `PASS  findings ledger (1 events, 1 findings; append-only since base)` | c953fe6 | 2026-12-19T16:17:40Z | Pass | R-5 |
| AC-5 | read `skills/harness-review/SKILL.md`, `templates/REVIEW.md`, `skills/sprint-contract/SKILL.md`, README, kit `AGENTS.md` | 0 | packet, fresh context, record header, verdicts, bypass rule and branch protection described; kit AGENTS.md records the D2 review step | c953fe6 | 2026-12-19T16:17:40Z | Pass | |
| AC-6 | `bash tests/run.sh` (sh, dash, `bash --posix`, symlinked TMPDIR); self-test; shellcheck; `./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove` before the review | 0 · 1 · 0 · 1 | 270/270 each; self-test exits 1; shellcheck clean; strict gate: every check passes except check 26, which needs the review this evidence goes into | c953fe6 | 2026-12-20T06:10:31Z | Pass | Check 26 itself runs after the review: in the publish script's strict gate and in CI. Not claimed here (review 2, R5) |

Correction, 2026-12-20 (KIT-WORKFLOW-003C, from 003B's review 3, R4): the SHA and UTC on AC-1 to AC-5
are those of the first GREEN run (c953fe6, 2026-12-19T16:17:40Z). Amendments 4 and 5 changed the
code after that, and the rows were not re-stamped. The final runs that cover them are the four-way
suites of 2026-12-20T06:10:31Z (270/270) and review 3 (ship). The rows stay as written: this is history.

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T15:29:43Z, clean checkout of `c953fe6`: 227/227.
- **RED** 2026-12-19T15:27:28Z: `bash tests/run.sh review` against the unchanged gate, exit 1, 1/20 (k03 vacuous); no SETUP-ERROR.
- **After check 26, before amendment 1:** the full suite was 216/247. The 31 failures were exactly the earlier cases that set up a PENDING_REVIEW feature with no review; each passed once `rv_ok` was appended, so check 26 was the only cause.
- **GREEN (before review 1)** 2026-12-19T15:54:34Z: 248/248 under each shell.
- **RED for the review-1 fixes** 2026-12-19T16:03:17Z: the 11 new cases each failed against the pre-fix code.
- **GREEN (before review 2)** 2026-12-19T16:17:40Z: 259/259 under each shell.
- **RED for the review-2 fixes** 2026-12-20T05:57:52Z: 10 of the 11 new cases failed against the pre-fix code; c32 (open Medium/Low don't block) was a guard already true.
- **GREEN** 2026-12-20T06:10:31Z: 270/270 under each shell.

## Changed tests

| Test | Change | Why |
|---|---|---|
| `tests/fixtures/deliverables/d01-all-present` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/deliverables/d06-no-manifest-silent` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/deliverables/d09-heading-prefix-matches` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/deliverables/f01-register-ok` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/deliverables/f03-confirmed-with-poc-file` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/deliverables/f09-not-required-silent` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/deliverables/k01-fixed-confirmed-finding-counts` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/deliverables/l01-log-ok` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/evidence/e01-complete` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/evidence/s01-stale-reported` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/evidence/s03-fresh-passes` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/evidence/s04-undeclared-skips` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/evidence/v02-run-verify-passes` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/evidence/v03-no-flag-no-run` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/evidence/v04-no-recursion` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/onboard/g01-report-only-exits-0` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/onboard/g03-blocking-exits-1` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/a02-new-endpoint-passes` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/a03-removal-amended-passes` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/a04-declared-not-run-skips` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/c02-deleted-test-with-row` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/c04-rename-one-row` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/c06-no-test-changes` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/g01-prove-skips-without-flag` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/g02-prove-runs-with-flag` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/g04-no-proof-block-silent` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/k02-claim-with-passing-id` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/k04-old-lines-ignored` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/k05-code-block-ignored` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/k06-proof-id-counts` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/proof/k07-inline-code-ignored` | setup ends with `rv_ok` | it sets up a PENDING_REVIEW feature with no review, which check 26 now fails; the case is about something else, so it gets a passing review (amendment 1). For `onboard/g01` and `g03`, which expect exactly one failure, that keeps the count at one |
| `tests/fixtures/review/c18-pass-in-same-change-fails` | expect split into two lines | the message now names the files touched (review 2, R2); same assertion |
| `tests/fixtures/review/k01-packet-has-only-allowed-inputs` | expect gains the contract and evidence titles | review 1, R9: it checked only section headings, not their contents |

## Log

- **Ledger**: KIT-ONBOARD-027B recorded PASS (David, "record pass"; merge `c953fe6`) and archived. Approval of this contract taken from "proceed with the next contract" and stated back to David before execution.
- **`scripts/harness_review.py`** (new): `tree` (a temporary index: HEAD, or the working tree with `--worktree`, minus `reviews/<ID>.md`, written as a tree), `pack` (instructions with the record header pre-filled with Base and Reviewed tree, the REVIEW template, contract, evidence, AGENTS.md and `git diff base tree` excluding the record), `check` (check 26).
- **`scripts/review-pack.sh`** (new): resolves the base like the gate, writes the packet to `$TMPDIR/review-packet-<ID>.md`, prints its path, Base, Reviewed tree and the diff size.
- **`scripts/harness_findings.py`**: `record <state> <source> <input>` appends `open` events with `source`, reusing the O5 parser and fingerprints; reports the IDs it skipped.
- **`scripts/verify-harness.sh`**: check 26 after check 15.
- **`scripts/harness_trace.py`**: check 7 treats `reviews/findings.events.jsonl` as bookkeeping (amendment 3).
- **Before the review** (15:43Z): the REVIEW template told the reviewer to append findings to the ledger, which was part of the reviewed tree, so following it would void the review. The reviewed tree now leaves out the ledger too; `k04` was RED (0/1) first. The full suite was rerun four ways after that fix.
- **Docs**: `harness-review` SKILL (fresh context, packet, bypass rule, limits), REVIEW template header and findings table, sprint-contract SKILL (review before PENDING_REVIEW), README, kit AGENTS.md (the D2 review step).
- **Fixtures**: 43 under `tests/fixtures/review/` (21 before review 1, including k04; 11 after review 1; 11 after review 2); helpers `rv_record`, `rv_ok`, `rv_change`; 31 earlier fixtures gained `rv_ok` (Changed tests above).
- **Review 1** (fresh-context subagent, packet tree `5b4816f`): verdict **changes**, R1 High (an unfilled header passed check 26; reproduced by the executor) and R2–R9. Kept at `docs/harness/reviews/KIT-WORKFLOW-003B-review1.md`, relayed to David unedited; he said "proceed" to fixing R1–R5, R7–R9 and approved amendments 1–3 (R6).
- **Fixes** (amendment 4): 11 new fixtures, RED 11/11 at 16:03:17Z; `harness_review.py` (exact values, placeholders, severity and status normalising, heading findings, PASS-in-same-change, Base ancestry, Executor cross-check, empty fields; packet refuses a dirty tree and diffs from the merge base); CI (`--strict`, PR head checkout, branch named); template (one Findings table, Critical/High/Medium/Low, findings JSON format); skill, README and contract state check 26's exact scope.
- **Review 2** (new fresh-context subagent, tree `84c0c01`): verdict **changes**, R1 High: a PR could point STATE.md at a contract already PASS and pass `--strict` with no review, even for gate edits (reproduced by the executor with a base where 027B is PASS: green). Kept at `docs/harness/reviews/KIT-WORKFLOW-003B-review2.md`; relayed to David, who said "proceed" (2026-12-20).
- **Review 2 also caught an executor error (R5):** this file's AC-6 row claimed "strict gate green including check 26 on this slice's own fresh-context review" before that review existed, and the prediction was wrong. The row now states only what ran.
- **Fixes** (amendment 5): bookkeeping-only rule for PASS contracts; Base = merge base; lenient name match; fail-closed findings over every table; heading rule; CI `env:`; docs.
- **Review 3**: a new fresh-context subagent on the committed change, at `docs/harness/reviews/KIT-WORKFLOW-003B.md`.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F20 | High | Review 2 R1: work could ride on a contract already PASS (check 26 silent) | fixed here (amendment 5, c22) |
| F21 | Medium | Review 2 R5: the executor wrote a predicted gate result as fact | fixed here (wording; results recorded only after they run) |
| F19 | High | Review 1 R1: check 26 passed an unfilled review header (first word of each field read) | fixed here (amendment 4, c13) |
| F18 | Medium | The REVIEW template told the reviewer to append findings to the ledger, which would have moved the reviewed tree and voided the review | fixed here (amendment 3, k04) |
| F16 | Low | Fixture suite run time (247 cases) | still open; slice 8 |
| F2 | Medium | Check 1 accepts prose as a runnable `verify` | still open |

## Decisions taken in EXECUTE

Amendments 1–5 in the contract.
