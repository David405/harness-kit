# SPRINT CONTRACT — KIT-WORKFLOW-003B: review by someone who didn't build it

**Status:** APPROVED 2026-12-19 (David: "proceed with the next contract", taken as D1–D5 as proposed, including D2's standing permission; branch confirmed). **Kit:** `master` at `c953fe6` (v2.7-rc + 7b).

## Work-type profile (required)

- [x] `service`: `scripts/review-pack.sh`, gate check 26 and the ledger link are code with fixture tests; the skill and template are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh review` (and all). Linux `sh` (dash) and macOS `sh` (bash 3.2) (F7, F11).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 4. Done signal **AC-14**: fresh-context review, REVIEW record, bypass rule, shared findings ledger (KIT-WORKFLOW-003 AC-R1–R4). ERD row: "PENDING_REVIEW without a review record fails; a bypass-merge fixture without a record fails".
- **Gap closed:** KIT-WORKFLOW-003 G4, "Self-review only, and bypass merges with zero review". Every `docs/harness/reviews/<ID>.md` the kit has today is the executor grading its own work.
- **Requirement:** **R-1** ("proof the work that has been done"), **R-5** (no duplicate findings).
- **Rules actively satisfied:** **CON-4**, **CON-5**, **CON-6**, **CON-7** (the gate checks a review exists; PASS stays human), **CON-8** (the reviewer gets data, not the executor's transcript), **CON-11** (`REV-nnnn`), **CON-13**.

## Problem

The kit proves a lot mechanically now: RED was a real run, the fix fails at base and passes at head, every criterion has an evidence row. But the judgement calls are made by the agent that wrote the code: whether a proof test tests enough, whether a section says what it should, whether the design is right. Its review file says "self-review" and the gate accepts it. On a solo repo David can't approve his own PRs, so every merge is a bypass, and nothing records that anyone other than the builder looked. A review also can't be tied to what actually merged: change one line after the review, and the record still says "ship".

## Scope — WILL do

1. **Review packet:** `scripts/review-pack.sh <contract> [--base <ref>]` writes one Markdown file (outside the repo, path printed) holding **only** what AC-R1 allows: the REVIEW template and instructions, the contract, the diff against base, the evidence file, AGENTS.md. Never the executor's transcript or notes. It prints the two values the reviewer copies into the record: **Base** (commit) and **Reviewed tree** (the git tree of the change with the review record itself left out).
2. **Review record** (`templates/REVIEW.md` gains a header): `Reviewer` (agent and model, or a person), `Context` (`fresh` or `human`; `self` is still accepted for drafts but never passes check 26), `Executor` (who built it), `Base`, `Reviewed tree`, `Verdict` (`ship`, `changes` or `block`), and findings with severity and status. AC-R2.
3. **Check 26 (independent review),** for a v2.7 contract at PENDING_REVIEW (FAIL skips, like check 15):
   - `<state>/reviews/<ID>.md` exists with the header fields;
   - `Context` is `fresh` or `human`, and `Reviewer` differs from `Executor`;
   - `Reviewed tree` equals the tree of HEAD with the record removed: the review covers exactly what is merging, and **any change after the review invalidates it** ("the change moved since it was reviewed: review again");
   - `Verdict` is `ship`;
   - no finding with severity High or Critical is still `open`.
4. **Bypass rule (AC-R3):** on a solo repo every merge is a bypass of human approval, so check 26 runs in PR CI on every PR. A PR can merge green only with a fresh or human review of its exact tree. The `harness-review` skill states this; the README says to require the `verify` status check in branch protection so a bypass of a red check shows in GitHub's audit log (D4).
5. **Shared findings ledger (AC-R4):** `scripts/harness_findings.py record <state> <review:ID | daily> <findings.json>` appends `open` events with a `source` field, using the same fingerprints as O5. A finding already in the ledger (from O5, a review or the daily review) gets no new ID. The review record's findings cite their `REV-nnnn`. Check 25 accepts the new event kind and field.
6. **Skill:** `harness-review` gains "fresh context": build the packet, hand **only** it to a reviewer that didn't take part (a new session, a subagent, or a person), and have them write the record. For the kit's own slices the executor runs that step as D2 says.
7. **Dogfood:** this slice's own review is a fresh-context review that passes check 26.

## Scope — will NOT do (this sprint)

- Reading GitHub's review API in CI (D4); identity-backed independence (an agent GitHub account, ERD D5).
- The daily review (slice 6); this slice only gives it the `record` path and `source` field.
- Re-reviewing the kit's merged slices: their self-review records stay as history.
- PR-body claims lint (a candidate kept for slice 8).

## Target

- **Repo:** `David405/harness-kit`.

## Branch (feature branch — mandatory)

`feat/kit-027-s4-review`, from `master` at `c953fe6` (rebuilt after PR #31 merged). It also records KIT-ONBOARD-027B PASS (David, 2026-12-19, "record pass").

## Decisions (D1–D5 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | What makes a review count | `Context: fresh` or `human`, a `Reviewer` different from the `Executor`, and a `Reviewed tree` equal to what's merging | Accept any record labelled "fresh" (an agent can write the label; nothing ties it to the code) | Locked (David, 2026-12-19) |
| D2 | Who reviews the kit's own slices | **Standing permission** for the executor to launch a fresh-context subagent for each slice's review, given only the packet (it writes the record; I relay its verdict and findings unedited) | You open a separate session with the packet each time, or review yourself | Locked (David, 2026-12-19) |
| D3 | Verdicts and severities | `ship` passes; `changes` and `block` fail; an open High or Critical fails whatever the verdict | Only `block` fails (a "changes" verdict could merge) | Locked (David, 2026-12-19) |
| D4 | Bypass detection | Check 26 in PR CI on every PR (solo repo: every merge is a bypass), plus branch protection requiring the `verify` check so a bypass of a red check is logged by GitHub | Query GitHub's reviews API from CI (David can't approve his own PRs, so it would always say "no review") | Locked (David, 2026-12-19) |
| D5 | Self-reviews already merged | Left as history; check 26 applies to contracts at PENDING_REVIEW from this slice on | Backfill fresh reviews for the merged slices (no gate value now; they're PASS) | Locked (David, 2026-12-19) |

## Tests first

### BASELINE
2026-12-19T15:29:43Z: `bash tests/run.sh` on a clean checkout of `c953fe6`: **227/227**, run before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T15:27:28Z: `bash tests/run.sh review` against the unchanged `c953fe6` gate (`git diff --quiet origin/master -- scripts/` held), exit 1, **1/20 passed**, no SETUP-ERROR. The one pass, `k03-tree-excludes-the-record`, was vacuous: both sides were empty while `harness_review.py` didn't exist. Every other case lacked its expected line, and fail cases exited 0.

### GREEN
`bash tests/run.sh` **270/270** (227 earlier + 43 new; 31 earlier cases gained a review, amendment 1), under `sh`, `dash`, `bash --posix` and a symlinked `TMPDIR`. Evidence: `docs/harness/evidence/KIT-WORKFLOW-003B.md`.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures planned (CON-6): **review-pack** `packet-has-only-allowed-inputs` (contract, diff, evidence, AGENTS.md; no other file content), `packet-prints-base-and-tree`, `tree-excludes-the-record`; **check 26** `fresh-review-passes`, `human-review-passes`, `no-record-fails`, `self-review-fails`, `reviewer-is-executor-fails`, `tree-moved-after-review-fails`, `verdict-changes-fails`, `open-high-fails`, `fixed-high-passes`, `work-in-progress-skips`, `v26-skips`; **bypass** `pr-without-record-fails` (the ERD's bypass fixture); **ledger** `review-finding-recorded-open`, `same-issue-review-then-daily-one-id`, `baseline-then-review-one-id`, `check25-accepts-source`.

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/review-pack.sh` | the review packet | new |
| `scripts/harness_review.py` | packet, reviewed-tree, check 26 | new |
| `scripts/harness_findings.py` | `record --source`, `open` events | [GROUNDED] |
| `scripts/verify-harness.sh` | check 26 | [GROUNDED] |
| `tests/fixtures/review/**` | fixtures | new |
| `tests/lib.sh` | review-record helpers | [GROUNDED] |
| `skills/harness-review/SKILL.md` | fresh context, packet, bypass rule | [GROUNDED] |
| `skills/harness-review/templates/REVIEW.md` | record header | [GROUNDED] |
| `skills/sprint-contract/SKILL.md` | review step before PENDING_REVIEW | [GROUNDED] |
| `README.md` | independent review; branch protection | [GROUNDED] |
| `AGENTS.md` | the kit's review step (D2) | [GROUNDED] |
| `FEATURES.json` | 003B status; 027B moved out | [GROUNDED] |
| `FEATURES.archive.json` | 027B PASS (if given) | [GROUNDED] |
| `docs/harness/STATE.md` | current contract (bookkeeping) | [GROUNDED] |
| `docs/harness/contracts/KIT-WORKFLOW-003B.md` | this contract | new |
| `docs/harness/evidence/KIT-WORKFLOW-003B.md` | evidence | new |
| `docs/harness/reviews/KIT-WORKFLOW-003B.md` | the fresh-context review | new |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#4 | traces: AC-14, R-1, CON-8 | observable: review-pack.sh writes a packet containing the contract, the diff against base, the evidence file and AGENTS.md and no other file's content, and prints Base and Reviewed tree; the tree leaves out the review record
AC-2 | slice: ERD-KIT-027#4 | traces: AC-14, R-1 | observable: check 26 passes a fresh or human review whose tree matches; it fails no record, a self-review, a reviewer equal to the executor, a tree that moved after the review, a changes verdict and an open High finding, each naming the reason
AC-3 | slice: ERD-KIT-027#4 | traces: AC-14, CON-7 | observable: a PR branch without a review record fails the gate (the bypass fixture); a FAIL-status feature and a pre-2.7 contract skip check 26 with the reason
AC-4 | slice: ERD-KIT-027#4 | traces: AC-14, R-5, CON-11 | observable: harness_findings.py record appends open events with a source; the same issue recorded from a review and then the daily review, or from O5 and then a review, keeps one REV ID; check 25 passes the ledger
AC-5 | slice: ERD-KIT-027#4 | traces: AC-14, R-1 | observable: the harness-review SKILL describes the packet, fresh context, record fields, verdicts and the bypass rule; REVIEW template has the header; README covers independent review and branch protection
AC-6 | slice: ERD-KIT-027#4 | traces: AC-14, CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos job; ./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove green on the branch, including check 26 on this contract's own fresh-context review
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (fixture and gate results)
- [x] BASELINE before the gate edit; RED before EXECUTE (check 8)
- [x] Portability: macOS `sh` (F7, F11)

## Edge cases / failure modes

- The reviewer asks for a change: the executor fixes it, the tree moves, check 26 fails until a new review of the new tree. Intended.
- A review finding the executor disagrees with: recorded `open`, or `disputed` with a reason; only `open` High/Critical blocks.
- FEATURES.json and STATE.md changes made after the review move the tree too: the executor finishes all bookkeeping before building the packet.
- A packet too large for a reviewer's context: the packet prints the file list and sizes; the reviewer may ask for the diff in parts. Not split automatically.

## Threat model

The gate can't prove who wrote a review record: an executor could write one and call it fresh. It runs only for the active v2.7 contract at PENDING_REVIEW (see the `harness-review` skill for the exact scope); outside that it skips, which `--strict` CI fails, and a feature set to PASS in the same change fails. What it does prove is that the record names a different reviewer, carries a `ship` verdict, and covers exactly the tree that merges. That turns "someone looked" from a claim into a checkable statement about specific code. The remaining trust is in the process: the packet contains no transcript, and for the kit's own slices David sees the subagent's verdict and findings relayed unedited. Identity-backed independence needs ERD D5 (an agent account).

## Blocking questions (gates)

None. Approved with D1–D5 and the branch, 2026-12-19; 027B PASS recorded.

## FEATURES.json entry

`KIT-WORKFLOW-003B`, verify `bash tests/run.sh review`, FAIL → PENDING_REVIEW by the executor when green and freshly reviewed. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. 31 earlier fixtures that set up a PENDING_REVIEW feature and expected the gate to pass now end with `rv_ok` (a passing fresh review of their tree). Each was confirmed to fail only on check 26 before, and pass after; they're listed in the evidence's Changed tests. Paths: `tests/fixtures/deliverables/*/setup.sh`, `tests/fixtures/evidence/*/setup.sh`, `tests/fixtures/onboard/*/setup.sh`, `tests/fixtures/proof/*/setup.sh` (only the 31 listed change) | Check 26 is meant to fail exactly those cases: "PENDING_REVIEW without a review record fails" | David, 2026-12-19 ("proceed", after the review flagged them as R6) |
| 2026-12-19 | 2. Check 26 is silent for a feature already PASS (its record is history); `harness_findings.py record` shares the O5 code, writes `open` events with `source` and `by` set to the source, and names the existing IDs it skipped | D5; AC-4 needs the existing ID reported | David, 2026-12-19 ("proceed", after the review flagged them as R6) |
| 2026-12-19 | 3. The reviewed tree also leaves out `reviews/findings.events.jsonl`: the reviewer records findings there after reviewing (AC-R4), which would otherwise move the tree and void the review just written. Check 25 keeps that file append-only. For the same reason check 7 (`scripts/harness_trace.py`) treats it as bookkeeping, like the evidence and review files. Fixture `review/k04-ledger-append-keeps-tree`, RED 2026-12-19T15:43:58Z (exit 1, 0/1) before the fix | Found before handing the slice to its reviewer: the template's own instruction conflicted with check 26 | David, 2026-12-19 ("proceed", after the review flagged them as R6) |
| 2026-12-19 | 4. Fixes for the first fresh-context review (verdict `changes`), each with a failing fixture first (RED 2026-12-19T16:03:17Z, 11/11 failed): **R1** exact field values, placeholders rejected (c13); **R2** `Major` counts as High, a status starting "open" counts however formatted, severity headings outside the table fail, template moved to Critical/High/Medium/Low and a single table (c14–c17); **R3** a feature set to PASS in the same change fails (c18), CI runs `--strict`, and the skill, README and threat model state check 26's exact scope; **R4** `review-pack.sh` refuses a dirty working tree and packs HEAD (k05); **R5** the packet diffs from the merge base (k06), and CI checks out the PR head and names its branch; **R7** Base must be an ancestor of HEAD (c20) and Executor must match the evidence's `**Executor:**` line (c19); **R8** an empty field is reported as missing, not a traceback (c21); **R9** contract and evidence wording, k01 checks section contents, the template documents the findings JSON. Also touches `.github/workflows/harness.yml` and `skills/harness-review/templates/REVIEW.md` | First review, kept as `docs/harness/reviews/KIT-WORKFLOW-003B-review1.md`; the second review is `docs/harness/reviews/KIT-WORKFLOW-003B.md` | David, 2026-12-19 ("proceed") |
| 2026-12-20 | 5. Fixes for review 2 (verdict `changes`), each with a failing fixture first (RED 2026-12-20T05:57:52Z, 10 of 11 failed; c32 is a guard): **R1/R2** a change may sit under a PASS contract, or set one to PASS, only if it touches nothing but bookkeeping (FEATURES, STATE.md, evidence, reviews); any other file fails (c22, c23; c18's expectation split into two lines because the message now names the files); **R3** Base must be the merge base (c24); **R4** names compared ignoring case, spacing and final punctuation (c25); **R6** findings fail closed and every table with Severity and Status is read, and the heading rule no longer catches "High-level" (c26–c32); **R7** CI passes the branch name through `env:`, README suggests "require branches to be up to date"; **R5/R8** evidence states only what has run; counts, order and wording corrected; findings JSON is saved outside the repo. Review 2 kept as `docs/harness/reviews/KIT-WORKFLOW-003B-review2.md` | Second review: `docs/harness/reviews/KIT-WORKFLOW-003B-review2.md` | David, 2026-12-20 ("proceed") |
