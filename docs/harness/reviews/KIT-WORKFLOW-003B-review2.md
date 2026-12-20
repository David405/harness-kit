# REVIEW — KIT-WORKFLOW-003B (review 2)

- **Reviewer:** Claude subagent (general-purpose), fresh context, review 2
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** c953fe6ea0f39bddb929f9623ee1f63379001637
- **Reviewed tree:** 84c0c01eac2bec899e2d519bce84b8b845af2aca
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | High | Check 26 says nothing when the active contract's feature was already PASS at base. So a PR that points STATE.md at an old PASS contract (or runs on a repo whose active feature was set PASS on master) can change code, the gate included, with no review, and `--strict` stays green. This is the route review 1's R3 named ("point STATE.md at another contract"). The SKILL, README and threat model now say strict CI closes it. Reproduced | open |
| R2 | Medium | The c18 rule ("set to PASS in the same change as its work") never looks at the work. A PR that only records PASS after merge (bookkeeping, nothing else) fails check 26, and its message contradicts what happened. PASS can then only go in by a direct push or bundled into the next slice, and a direct push creates the R1 state. Reproduced | open |
| R3 | Medium | `Base` is only checked to be an ancestor of HEAD, not to equal the merge base with the gate's base. `review-pack.sh --base HEAD~1` gives the reviewer just the last commit's diff, and check 26 still prints "covers this tree" for a record that never showed most of the change. Reproduced | open |
| R4 | Medium | The Executor cross-check is an exact string match, so trailing punctuation fails it. The evidence line is `Claude (Opus 5.5), the session that built this slice.` (with a full stop), and this record's Executor (without one, as instructed) fails check 26. As committed, this slice's own gate cannot go green on this header (AC-6). Reproduced | open |
| R5 | Medium | The evidence claims results that did not exist when it was written. The AC-6 row (16:17:40Z) says "strict gate green including check 26 on this slice's own fresh-context review", Pass (local), but at that point the only review was review 1 (verdict `changes`) and review 2 did not exist. FEATURES.json and STATE.md also say "two fresh-context reviews (first: changes, fixed); strict gate green" before review 2. A predicted result is presented as fact | open |
| R6 | Low | The findings-table parse fails open on formatting variants. `High (security)`, `Blocker`, `still open`, `not fixed` and `unresolved` all pass, and a table under `## 13. Findings` or under a `###` sub-heading isn't read. The severity-heading rule also fails ordinary headings: `## High-level summary` fails the record. Reproduced | open |
| R7 | Low | CI puts a PR-controlled value straight into a shell script: `git checkout -q -B "${{ github.head_ref }}"` (GitHub's documented injection pattern). It gains nothing here, since the trigger is `pull_request`, permissions are `contents: read` and PR code runs anyway, but it should go through `env:`. On `workflow_dispatch` the value is empty and the step fails. With a head-SHA checkout, the merge result is never gated: the README should also suggest "require branches to be up to date" | open |
| R8 | Low | Stale bookkeeping: the evidence Log says "20 under tests/fixtures/review/" (there are 32); "Decisions taken in EXECUTE: Amendments 1–2" (there are 4); "Uncommitted until David publishes" (it is committed, 3c90e9c). The amendments table is ordered 1, 4, 3, 2. The template's `findings.json` step writes the file into the repo root, where committing it moves the tree (the second half of review 1's R9) | open |

## Finding details

#### R1: a PASS active contract makes check 26 silent, so an unreviewed PR passes `--strict`

**Severity:** High

**Location:** `scripts/harness_review.py` `cmd_check` (the `st == "PASS"` branch: `return` with no output); `skills/harness-review/SKILL.md` "What check 26 covers, exactly"; `README.md`; contract Threat model.

**Problem:** When the active contract's feature is PASS at base, check 26 prints nothing: no PASS, no SKIP. `--strict` turns only SKIP into a failure, so the gate is green. Nothing else checks that the active contract is still open work. Check 7 only confines the diff to the old contract's impact map, and a slice's impact map is usually broad (this kit's includes `scripts/verify-harness.sh`).

Reproduced in a scratch copy. Master is the reviewed 003B tree with a `ship` record and 003B at PENDING_REVIEW. The branch changes STATE.md to name `KIT-ONBOARD-027B.md` (PASS in the archive) and appends a line to `scripts/verify-harness.sh`. `verify-harness.sh --strict --base origin/master` gives `harness verify: green (0 skipped)`, with no check-26 line at all. A second scenario: 003B is set PASS on master, and a drive-by PR edits `scripts/harness_review.py` (in 003B's impact map). Same result: green.

**Why it matters:** This is the slice's central promise (scope item 4: "A PR can merge green only with a fresh or human review of its exact tree"), and review 1 flagged exactly this route. Amendment 4 says R3 is fixed, and the docs now claim more than before. The SKILL says "So a PR passes CI without an independent review only if none of its contract checks apply and CI isn't strict. The kit's CI is strict." The README says "with `--strict` … a PR with no applicable contract fails rather than passing quietly". The threat model says "outside that it skips, which `--strict` CI fails". All three are false for the PASS case, which the SKILL's own bullet list describes as "silent". The bypass takes no forged record, just a one-line STATE.md edit, and an honest drive-by fix on a consumer repo whose last feature went PASS on master gets the same green.

**Suggested fix:** In the PASS-at-base branch, if `base...HEAD` changes anything outside bookkeeping (the paths `harness_trace.cmd_contain` already treats as bookkeeping), FAIL with "the active contract is already PASS: open a new contract for this change", or print SKIP so `--strict` fails. Also FAIL when a PR changes STATE.md's current contract to one whose feature is PASS. Add fixtures for both routes, and align the SKILL summary sentence, README and threat model with what the code does.

#### R2: a PASS-only bookkeeping PR fails check 26

**Severity:** Medium

**Location:** `scripts/harness_review.py` `cmd_check`, the `base_status(fid, base) != "PASS"` test.

**Problem:** The rule compares only the status at base with the status at HEAD. Reproduced: on top of a master holding the reviewed 003B, a branch whose only change moves 003B to the archive as PASS gets `FAIL independent review: KIT-WORKFLOW-003B is set to PASS in the same change as its work: PASS is recorded after merge, by a human`. The change *is* the after-merge human record, and it contains no work.

**Why it matters:** The documented way to record PASS ("after merge, by a human") is red in a strict CI. The workarounds are a direct push to master, which on a repo that requires `verify` is a logged bypass and leaves master in the R1 state, or bundling PASS into the next slice's branch, as this kit does. Consumers aren't told which.

**Suggested fix:** FAIL only when the same diff also changes files outside bookkeeping. Allow a diff made only of FEATURES/archive/STATE changes. Add a pass fixture for the bookkeeping-only PR.

#### R3: Base isn't pinned to the merge base

**Severity:** Medium

**Location:** `scripts/harness_review.py` `cmd_check` (the Base check); `scripts/review-pack.sh --base`.

**Problem:** Check 26 accepts any commit that is an ancestor of HEAD. Reproduced: `rv_change` is followed by a commit adding `src/evil.ts`, then one adding `src/b.ts`. The packet is built with `--base HEAD~1` and the record copies its Base and tree. The packet's diff holds only `src/b.ts`, and the gate prints `PASS independent review (fresh: …; verdict ship; covers this tree)`.

**Why it matters:** The tree hash proves the record names the merging tree, not that the reviewer was shown it. "Review only the fixes since review 1" is a natural thing to do by accident, and the gate would bless it. No forgery is needed.

**Suggested fix:** Require `Base` to equal `git merge-base <gate base> HEAD`, which `cmd_check` already receives as `base`. If incremental re-review is wanted, make it explicit (for example a `Prior review:` field) rather than implied.

#### R4: the Executor cross-check fails on a full stop

**Severity:** Medium

**Location:** `scripts/harness_review.py` `cmd_check`, the evidence `**Executor:**` comparison.

**Problem:** The regex takes the evidence line to end of line, punctuation included. Reproduced in scratch: with this record's header as given and verdict `ship`, `harness_review.py check docs/harness/contracts/KIT-WORKFLOW-003B.md docs/harness origin/master` gives `FAIL independent review: Executor is 'Claude (Opus 5.5), the session that built this slice', but the evidence says 'Claude (Opus 5.5), the session that built this slice.'`.

**Why it matters:** This is a false fail on a prose field. As committed, the dogfood (scope item 7, AC-6) can't go green with the header the reviewer is told to use. c19 tests only a completely different name.

**Suggested fix:** Normalise both sides (strip trailing `.`, `,` and `;`, collapse whitespace, case-fold), or compare a short identifier rather than prose. Add a fixture with the punctuation variant.

#### R5: evidence and ledger claim a result before it happened

**Severity:** Medium

**Location:** `docs/harness/evidence/KIT-WORKFLOW-003B.md` AC-6 row; `FEATURES.json` and `docs/harness/STATE.md` notes for 003B.

**Problem:** The AC-6 row's key result includes "strict gate green including check 26 on this slice's own fresh-context review", timed 16:17:40Z. At that point the only record was review 1 (`changes`, which can't pass), and this review didn't exist. The ledger notes record "two fresh-context reviews (first: changes, fixed); strict gate green" before the second review had been run.

**Why it matters:** The kit's premise is that evidence is a recorded run, not a prediction (REVIEW §9: "A predicted RED … is a finding"). R4 shows the predicted green would in fact have been red.

**Suggested fix:** Mark AC-6's check-26 part as pending until the review exists, then rerun the strict gate on the final tree with the record and record that run. Write the FEATURES and STATE notes only after it.

#### R6: findings parsing fails open; heading rule fails ordinary headings

**Severity:** Low

**Location:** `scripts/harness_review.py` `BLOCKING`, `SEVERITY_HEADING`, the findings loop.

**Problem:** Severity must match exactly after `*`/`` ` `` stripping, so `High (security)` or `Blocker` with `open` passes. Status passes unless it *starts with* "open", so `still open`, `not fixed` and `unresolved` pass. Only the first `## Findings` section is read, and it stops at any sub-heading. Meanwhile `^#{2,4}\s+(critical|high|major)\b` matches `## High-level summary` (reproduced: FAIL) or `### Critical path`. All of these were reproduced through `rv_record`.

**Why it matters:** D3's "an open High or Critical fails whatever the verdict" is a backstop. It holds only for the exact spellings in the fixtures. Verdict must still be `ship`, which limits the impact.

**Suggested fix:** Fail closed. Match severity on its first word. A Critical or High row passes only when its status's first word is `fixed` or `disputed`. An unknown severity or status fails with "use Critical/High/Medium/Low and open/fixed/disputed". Restrict the heading rule to `#{3,4}\s+(Critical|High|Major)\s*:`.

#### R7: CI hygiene

**Severity:** Low

**Location:** `.github/workflows/harness.yml`, the "Harness discipline" step.

**Problem:** `${{ github.head_ref }}` is expanded inside `run:`. On `workflow_dispatch` both `head_ref` and the checkout `ref` are empty, so `git checkout -B ""` fails (`base_ref` was already empty there before this change).

**Suggested fix:** `env: HEAD_REF: ${{ github.head_ref }}` and `git checkout -q -B "$HEAD_REF"`. Guard or drop `workflow_dispatch` for this job. Mention "require branches to be up to date before merging" next to the branch-protection advice, since the merge result itself is no longer gated.

#### R8: stale bookkeeping

**Severity:** Low

**Location:** evidence Log and "Decisions taken in EXECUTE"; contract Amendments order; `templates/REVIEW.md` findings-JSON note.

**Problem:** See the table row.

**Suggested fix:** Update the counts and wording. Order the amendments by number. Tell the reviewer to write `findings.json` outside the repo (or under `$TMPDIR`) and pass that path.

## 0. Contract compliance

**Contract:** `docs/harness/contracts/KIT-WORKFLOW-003B.md`, profile `service`, APPROVED, D1–D5 locked. No tool attribution in the contract, evidence or the commit subject I saw (`3c90e9c`).

**Verified tree:** in the repo, `git rev-parse HEAD^{tree}` = `84c0c01…`, with no record committed and a clean working tree, so the packet's Reviewed tree is HEAD's tree. `git merge-base HEAD origin/master` = `c953fe6…`, which equals Base. The packet's diff file list matches `git diff --name-only c953fe6 HEAD`.

### Scope WILL

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Review packet | Met | k01–k06 pass on my rerun. The code packs HEAD's tree, refuses untracked or modified files (`dirty()`) and diffs from the merge base. Gap: Base not pinned (R3) |
| 2 | Review record header | Met | Template header, a single Findings table, Critical/High/Medium/Low |
| 3 | Check 26 | Partial | Every listed condition is implemented with fixtures (c01–c21). False fail on the Executor punctuation (R4); fail-open variants (R6) |
| 4 | Bypass rule | Partial | CI now runs `--strict` on the PR head, but a PASS active contract passes silently (R1), and a PASS-only PR false-fails (R2) |
| 5 | Shared findings ledger | Met | l01–l04 pass. Contract wording now matches the positional CLI |
| 6 | Skill: fresh context | Met | The SKILL "Fresh context" section; sprint-contract step 5. Its scope summary overclaims (R1) |
| 7 | Dogfood | Not met yet | This record is `changes`. Even with `ship`, the header as specified fails the Executor check (R4) |

**Scope will NOT:** no GitHub API, no daily review, no re-review of merged slices, no PR-body lint. Recording 027B PASS is declared in the Branch section.

**Impact map vs changed files:** 18 non-fixture paths changed. Not in the table: `.github/workflows/harness.yml` (named in amendment 4), `scripts/harness_trace.py` (amendment 3), `docs/harness/reviews/KIT-WORKFLOW-003B-review1.md` (named in amendment 4's reason) and the 31 fixture setups (amendment 1). All amendments now name David as approver; I can't verify his approval beyond the record. The 31 fixture edits are exactly 31 insertions of `rv_ok` and nothing else (`git diff --numstat`), matching the Changed-tests list.

### Success criteria

| AC | Result | Observable |
|---|---|---|
| AC-1 | Pass | `bash tests/run.sh review` 32/32 (copy of the repo): k01–k06 PASS. Caveat R3 |
| AC-2 | Pass as worded | c01–c09 and c12–c21 PASS with the named reasons. False fail R4; fail-open R6 |
| AC-3 | Pass as worded, intent not met | b01, c10, c11 and c18 PASS. The bypass still exists (R1), and c18 over-reaches (R2) |
| AC-4 | Pass | l01–l04 PASS (`record: 1 new open finding(s)`, `1 already recorded (REV-0001)`, `PASS  findings ledger (1 events, 1 findings; …)`) |
| AC-5 | Pass with overclaims | The documents cover everything listed. The scope summary is wrong (R1) |
| AC-6 | Fail at this tree | Full suite **259/259** on a clean copy (Linux, default `sh`). Review group 32/32 under `dash` and `bash --posix`. `shellcheck scripts/review-pack.sh` clean. Strict gate without `--run-verify --prove`: only check 26 fails (no record). Check 26 on this record's header fails on the Executor punctuation (R4). The evidence claimed this green before it existed (R5). macOS not run |

**Quality gates:** falsifiable criteria: Pass. BASELINE, RED and GREEN are recorded, including the RED for the review-1 fixes (11/11). Portability: `review-pack.sh` is POSIX and shellcheck-clean, the review group passes under dash and `bash --posix`, and the Python needs 3.7+. No bash 3.2 run.

### Review 1 follow-up

| Review-1 finding | Status | How verified |
|---|---|---|
| R1 unfilled header passes | Fixed | Read `cmd_check`: exact Context and Verdict sets, `<`/`>` placeholder test, Base ancestry and tree equality catch the remaining fields. c13 PASS on rerun |
| R2 Major, headings, `**open**`, `open (will fix)` | Fixed as reported | c14–c17 PASS. The template is on one scale with one table. Residual fail-open variants and a heading false fail are new R6 |
| R3 bypass overstated | Partly fixed | Strict CI, PR-head checkout and c18 are in. The PASS-at-base route ("point STATE.md at another contract") still passes strict silently (new R1), and c18 false-fails PASS-only PRs (new R2). The docs now overclaim more |
| R4 untracked notes leak | Fixed | `dirty()` refuses untracked, non-ignored files, and the packet is built from HEAD's tree. k05 PASS |
| R5 two-dot diff / CI merge ref | Fixed | `merge-base` in `cmd_pack`, k06 PASS, `ref: head.sha` in CI. Residual: Base not pinned to the merge base (new R3) |
| R6 amendments unapproved | Fixed (on the record) | All four amendment rows now name David ("proceed") |
| R7 Executor / Base unchecked | Fixed, with a regression | c19 and c20 PASS, but the exact match false-fails on punctuation (new R4), and the Base check is ancestry only (new R3) |
| R8 empty field traceback | Fixed | `header()` drops empty or backtick-only values, and the regex no longer crosses lines. c21 PASS (`lacks: Context`, no Traceback) |
| R9 docs and tests | Mostly fixed | The contract's CLI wording, k01 contents, g01/g03 rationale and JSON schema are done. Stale counts and wording, and the `findings.json` location, remain (new R8) |

## Threat model and stated scope

The admission that "the gate can't prove who wrote a review record" is honest, and it covers editing the record after review: the record is outside the reviewed tree, so its Verdict or Status can change without moving the tree. The claim "outside that it skips, which `--strict` CI fails" is not true for a PASS active contract (R1). The claim "covers exactly the tree that merges" is true of the hash, but not of what the reviewer was shown when Base is not the merge base (R3). With R1 and R3 fixed, the threat model would match the code.

## Risk assessment

**Overall risk:** Medium. Nothing regresses for consumers outside PENDING_REVIEW. But the control this slice adds can be skipped quietly by a one-line STATE.md edit, and the docs say otherwise.

**Merge recommendation:** Request changes. R1 needs code (fail or SKIP for a PASS active contract with non-bookkeeping changes, plus a STATE repoint check) and two fixtures. R2–R4 are small code changes with fixtures, and R5 is an evidence rerun after the final review.

## Positive observations

- Tying the review to a git tree hash, with the record and ledger left out, is simple and strong. k03 and k04 prove the exclusions, and c06 proves a later change voids the review.
- The review-1 fixes are real and each has its own RED. The 31 fixture edits are exactly `+rv_ok`.
- The packet is built from committed HEAD and refuses a dirty tree, which closes the notes-leak cleanly.
- `record` shares one code path with O5 and reports the existing ID it skipped.

## Could not verify

- The macOS bash 3.2 job, and the strict gate with `--run-verify --prove` (I ran strict without those two flags; only check 26 failed).
- CI on the PR, and David's approval of the amendments beyond what the contract records.
- I did not record these findings in `reviews/findings.events.jsonl`: my rules let me write only this file.
