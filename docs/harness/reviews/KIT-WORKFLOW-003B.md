# REVIEW — KIT-WORKFLOW-003B (review 3)

- **Reviewer:** Claude subagent (general-purpose), fresh context, review 3
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** c953fe6ea0f39bddb929f9623ee1f63379001637
- **Reviewed tree:** bed588c21490c9afe67654514e34cf67da484cde
- **Verdict:** ship

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | Low | `harness_review.py` `tables()` matches the header cells `severity` and `status` exactly, and doesn't strip `*` or backticks from them the way `clean()` does for rows. A Findings table whose header is `**Severity**`/`**Status**`, `Status (open/fixed)` or `Sev.`/`State` is skipped entirely, so an open High in it passes (reproduced: all four give `PASS independent review`). Findings written as a bullet list, or only as `**Severity:** High` under `## Finding details`, aren't read either. The template says the check "fails closed"; for header variants it fails open. The `ship` verdict still has to be chosen, which limits the impact | open |
| R2 | Low | The PASS branches of `cmd_check` (`work_files`) use `git diff --name-only`, which detects renames, so a file moved from a work path into `<state>/evidence/` or `<state>/reviews/` shows only its new, "bookkeeping" path. The deletion of the source is hidden. Reproduced: active contract PASS at base, `git mv tests/fixtures/review/c22-…/setup.sh docs/harness/evidence/c22-setup.sh`: check 26 prints nothing, and a plain `git rm` of the same file fails it. Check 7 caught it in my run only because the destination wasn't in the impact map. Also, the PASS-at-base branch prints no line at all when the change is bookkeeping-only or the base doesn't resolve, unlike the sibling branch, which prints PASS | open |
| R3 | Low | The SKILL says "a PR passes CI without an independent review only if none of its contract checks apply and CI isn't strict". A PR that edits `scripts/harness_review.py`, `scripts/verify-harness.sh` or `.github/workflows/harness.yml` also passes, because CI runs the PR's own gate and workflow. Reproduced: making `cmd_check` print PASS turns `--strict` green with no record. A forged record is easier and is already an accepted limit, so this adds no new capability, but the scope sentence and threat model should say so | open |
| R4 | Low | Evidence rows AC-1 to AC-5 are stamped `2026-12-19T16:17:40Z` with SHA `c953fe6`, but they cite fixtures c22–c32 that were written on 2026-12-20 (RED 05:57:52Z). The GREEN at 06:10:31Z covers them, so the result holds. The stamp is from a run that couldn't have included them, which is the same class as review 2's R5, though much smaller | open |

## Finding details

#### R1: header-cell variants hide the findings table

**Severity:** Low

**Location:** `scripts/harness_review.py`, `tables()` and the findings loop in `cmd_check`.

**Problem:** `head = [c.lower() for c in split_row(rows[0])]`, and the loop then runs only `if "severity" in head and "status" in head`. Header cells are not cleaned. A bolded header (the packet itself bolds its field names, so this formatting comes naturally), a header annotated like `Status (open/fixed)`, or a synonym like `State` makes the whole table invisible. If no table is recognised, nothing fails.

**Why it matters:** D3's backstop ("an open High or Critical fails whatever the verdict") is fail-closed for row values since review 2, but not for the table's own header. A record carrying `ship` and an open High is inconsistent, and the verdict is the main control, so the impact is small.

**Suggested fix:** Apply `clean()` to header cells and match on the first word (`severity…`, `status…`, `state`). Optionally FAIL when a `## Findings` section exists but has no recognised table, or read `**Severity:**` lines under `## Finding details`. Add a fixture with a bold header.

#### R2: rename detection in the PASS-branch work list

**Severity:** Low

**Location:** `scripts/harness_review.py` `work_files()` (and, already before this slice, `harness_trace.cmd_contain`).

**Problem:** `git diff --name-only mb HEAD` lists a rename only by its destination. `bookkeeping()` accepts any path under `<state>/evidence/` or `<state>/reviews/`, so moving a test or script there passes as bookkeeping under a PASS contract, or in a "record PASS" change.

**Why it matters:** It is a narrow route to removing a test or code without review. It's defence-in-depth only: check 7 still catches it unless the old contract's impact map declares the destination.

**Suggested fix:** Use `git diff --no-renames --name-only` here (and in check 7). Consider narrowing `bookkeeping()` to `evidence/<ID>.md`, `reviews/<ID>*.md` and the ledger, like check 7. Print a PASS line in the silent branch, so the result is visible.

#### R3: scope sentence omits gate self-modification

**Severity:** Low

**Location:** `skills/harness-review/SKILL.md` ("So a PR passes CI without an independent review only if…"); the contract's Threat model.

**Problem:** On `pull_request`, GitHub runs the PR's workflow file, and the job runs the PR's own `scripts/`. Any PR can therefore weaken check 26 for itself.

**Why it matters:** It is honesty of the stated scope, not a new capability. An executor willing to cheat can write a fake record more easily.

**Suggested fix:** Add one line to the SKILL and threat model: "a PR that changes the gate or the workflow is checked by its own changed gate; the reviewer and David must read those diffs". Optionally have CI also run check 26 from the base's copy of `harness_review.py` once it exists on master.

#### R4: stale evidence stamps

**Severity:** Low

**Location:** `docs/harness/evidence/KIT-WORKFLOW-003B.md`, Criteria rows AC-1 to AC-5.

**Suggested fix:** Restamp those rows with the 2026-12-20T06:10:31Z run that actually included c22–c32.

## 0. Contract compliance

**Contract:** `docs/harness/contracts/KIT-WORKFLOW-003B.md`, profile `service`, APPROVED, D1–D5 locked. Amendments 1–5 each give a reason and name David as approver. I can't verify his approval beyond the record. I found no tool attribution in the commit message (`e850bb5`), the contract or the evidence.

**Tree and packet:** `harness_review.py tree` in a scratch copy gives `bed588c…`, with HEAD = `e850bb5` and a clean working tree. `git merge-base HEAD origin/master` = `c953fe6…` = Base. I rebuilt the packet with `dash scripts/review-pack.sh` in the scratch copy. Apart from the first two lines, it is byte-identical to the packet I was given, so the packet holds only the template, contract, evidence, AGENTS.md and the diff.

### Scope WILL

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Review packet | Met | k01–k06 pass. It refuses a dirty tree, packs HEAD, diffs from the merge base, and my rebuild was identical |
| 2 | Record header | Met | Template header, one Findings table, Critical/High/Medium/Low, findings JSON saved outside the repo |
| 3 | Check 26 | Met | Exact values, placeholders, Reviewer ≠ Executor (normalised), Executor matches the evidence, Base = merge base, tree equality, `ship`, fail-closed row values. Residual R1 (header variants) |
| 4 | Bypass rule | Met | CI is `--strict` on the PR head. FAIL, missing and pre-2.7 skip, which strict fails. PASS-at-base with work fails, and so does PASS in the same change with work. README covers branch protection and up-to-date branches. Residuals R2 and R3 |
| 5 | Ledger | Met | l01–l04 pass. `record` shares the O5 path and reports existing IDs |
| 6 | Skill | Met | "Fresh context" section with its exact scope; sprint-contract step 5 points to it |
| 7 | Dogfood | Met by this record | Context `fresh`, Reviewer ≠ Executor, the Executor matches the evidence line apart from its final full stop, Base = merge base, tree = `bed588c`, verdict `ship`. Check 26 on this record in the scratch copy: `PASS independent review (…; verdict ship; covers this tree)` |

**Scope will NOT:** none of it shipped. No GitHub API, no daily review, no re-review of merged slices, no PR-body lint.

**Impact map:** every changed file is either in the table or covered by an amendment: the 31 fixture setups (amendment 1), `scripts/harness_trace.py` (3), `.github/workflows/harness.yml` (4), and review records 1 and 2 (4, 5). The 31 fixture edits are each exactly `+rv_ok`, as reviews 1 and 2 also confirmed.

### Success criteria

| AC | Result | Observable |
|---|---|---|
| AC-1 | Pass | `bash tests/run.sh review` 43/43 in scratch; packet rebuild identical |
| AC-2 | Pass | c01–c09, c12–c17, c19–c21, c24–c32 pass; I also reproduced Base-not-merge-base (`Base 0b978c9 is not the merge base with c953fe6`) and the punctuation-tolerant Executor match |
| AC-3 | Pass | b01, c10, c11, c18, c22, c23 pass. I reproduced both of review 2's R1 routes as FAIL, and the bookkeeping-only PASS change as PASS |
| AC-4 | Pass | l01–l04 pass |
| AC-5 | Pass | Read the SKILL, template, sprint-contract SKILL, README, AGENTS.md. Residual R3 on one sentence |
| AC-6 | Pass (Linux) | Full suite **270/270**, exit 0 (copy of the repo, bash runner). Review group 43/43 with the gate under `dash`. Self-test exits 1. `shellcheck scripts/review-pack.sh` clean. Strict gate with `--run-verify --prove` and this record: green, 0 skipped (scratch copy). macOS not run by me |

**Quality gates:** falsifiable criteria: Pass. BASELINE, RED and GREEN: Pass, including the separate REDs for the review-1 fixes (11/11) and the review-2 fixes (10/11, with c32 honestly noted as a guard). Portability: `review-pack.sh` and the `lib.sh` helpers are POSIX. I found no bash 3.2 hazard, but I didn't run macOS. Python needs 3.7+.

### Review 1 follow-up

| Review-1 finding | Result | How verified |
|---|---|---|
| R1 unfilled header passes | fixed | Read `header()` and `cmd_check`: exact Context and Verdict sets, `<`/`>` placeholder test. c13 passes |
| R2 Major, headings, bold, `open (will fix)` | fixed | c14–c17 pass. `MINOR` is an allow-list, so `Major` blocks. Header-cell variants are new R1 |
| R3 bypass overstated | fixed for the named routes | Strict CI; c18, c22, c23. I reproduced the STATE-repoint and the drive-by under a PASS contract: both FAIL. Gate self-edit is new R3 |
| R4 untracked notes leak | fixed | `dirty()` refuses; k05 passes; the packet is built from HEAD |
| R5 two-dot diff, merge ref | fixed | `merge-base` in `cmd_pack` (k06); `ref: head.sha` in CI; README asks for up-to-date branches |
| R6 amendments unapproved | fixed (on the record) | Amendments 1–5 name David |
| R7 Executor and Base unchecked | fixed | c19, c20, c24, c25; reproduced |
| R8 empty-field traceback | fixed | c21 passes; the regex no longer crosses lines |
| R9 docs and tests | fixed | Contract CLI wording, k01 contents, g01/g03 rationale, JSON schema and location |

### Review 2 follow-up

| Review-2 finding | Result | How verified |
|---|---|---|
| R1 PASS active contract silent | fixed | Reproduced both routes in scratch. STATE.md → 027B plus a `verify-harness.sh` edit, and 003B PASS on master plus a `harness_review.py` edit, each give `FAIL independent review: this change touches …, but its active contract … was already PASS at base`. c22 passes. The rename edge is new R2 |
| R2 PASS-only change false-fails | fixed | Reproduced: 003B set PASS, bookkeeping only → `PASS independent review (… set to PASS; this change touches only bookkeeping)`. c23 passes |
| R3 Base not pinned | fixed | Reproduced: a record with Base `0b978c9` fails against `c953fe6`. c24 passes |
| R4 Executor punctuation | fixed | `norm_name` strips final punctuation and case. Reproduced with this slice's evidence (it has a full stop): passes. c25 passes |
| R5 predicted result as fact | fixed | The AC-6 row now says check 26 is not claimed; FEATURES and STATE say "review 3 pending". Small residual in R4 |
| R6 findings fail open, heading false fail | partly | Row values now fail closed (c26–c31), `## High-level summary` is fine (c30), and every table with Severity and Status is read (c29). Header-cell variants still fail open (new R1) |
| R7 CI hygiene | fixed | `HEAD_REF` goes through `env:` with a `ref_name` fallback; README gives the up-to-date advice |
| R8 stale bookkeeping | fixed | Counts (43 = 21 + 11 + 11; 270 = 227 + 43), amendments ordered 1–5, "Amendments 1–5", committed-locally wording, `findings.json` outside the repo |

## Threat model and stated scope

The threat model is honest about the main residual: the gate can't prove who wrote the record, and the record sits outside the reviewed tree, so it can be edited after review. The SKILL's "What check 26 covers, exactly" now matches the code for FAIL, absent, pre-2.7, no contract, PASS at base and PASS in this change; I reproduced each. Two gaps remain, both Low: the bypass through a PR's own gate edits (R3), and rename hiding in the bookkeeping-only paths (R2). Under `--strict` in CI, I found no way to get check 26 green on a PENDING_REVIEW change without a record that names this exact tree, the merge base and `ship`, other than writing that record yourself (stated) or editing the gate (R3).

## Risk assessment

**Overall risk:** Low. The control does what the contract says. Review 2's High is closed, and I could reproduce the fix. What remains is defence-in-depth and wording.

**Merge recommendation:** Approve with minor changes. R1–R4 can be follow-ups. None of them lets an honest workflow pass without a review.

## Positive observations

- The fix for each review came with its own failing fixture first, and the evidence honestly reports the one guard that was already green (c32).
- The fail-closed allow-list (`MINOR` / `CLOSED`) is the right shape: unknown wording blocks.
- The bookkeeping-only rule closes the PASS-contract route without breaking the human's after-merge PASS change.
- The packet is reproducible byte for byte from the committed tree.

## Could not verify

- The macOS bash 3.2 job, and CI on the PR.
- The gate in the real repository. In a scratch copy (HEAD `e850bb5`, `origin/master` = `c953fe6`, this record copied in, uncommitted) `./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove` gave `PASS  independent review (fresh: …, review 3; verdict ship; covers this tree)` and `harness verify: green (0 skipped)`. Once the record is committed, the publish script and CI should rerun this.
- David's approval of the amendments beyond what the contract records.
- I did not record these findings in `reviews/findings.events.jsonl`: my rules let me write only this file.
