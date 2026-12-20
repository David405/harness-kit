# PR Review — KIT-RELEASE-027 (release v2.7, lean)

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5), independent reviewer given only the packet
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ea4d9197c6d01649472ca885079ac3e56eca9a19
- **Reviewed tree:** cb8dfff616dad4275d2c1ed1f9a05ee559d648eb
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | Medium | Scope WILL 1 is Partial: the contract's end-to-end state includes a "findings ledger", but `e2e_repo` in `tests/lib.sh` adds no `findings.events.jsonl`, and the evidence's AC-1 list of what the fixture holds leaves the ledger out. Check 25 therefore probably passes on an empty or absent ledger, so the whole-flow case never puts a real ledger through the gate. | open |
| R2 | Medium | AC-1 / AC-18 ("every gate check runs and passes") is only partly proven. `e01/expect` asserts four PASS lines (checks 26, run-verify, RED, PASS records), the green summary, and that no FAIL/WARN/SKIP line appears. A check that prints nothing, or prints a vacuous PASS (for example 20 API surface, 21 claims, 22-25 with no inputs), would still pass. `e02` shows that check 26 is live. It does not show that the e01 state exercises checks 14-25. | open |
| R3 | Medium | Part of AC-2 can't be verified from the packet. The diff header says only "the review record left out", but `docs/harness/reviews/findings.events.jsonl`, which is in the impact map and in AC-2, is also missing from the diff. The evidence says this is "by design", which is honest, but it gives no reason. So the REV-0001/0002 resolve at `b738740` and the text and severity of REV-0003 to REV-0008 (which the CHANGELOG's Known issues repeats) are unreviewed content in the tree this record covers. | open |
| R4 | Medium | The packet gives no support for several CHANGELOG.md claims, and no evidence row checked them. They are: "Contracts written for v2.6 keep passing: the new checks skip them (the `pre-2.7` marker and the `*-v26-*` fixtures cover this)"; "The gate starts in report-only mode in a repo it hasn't seen; you make it blocking" / "moves from report-only to blocking once, by a human"; the descriptions of checks 20, 21, 23 and 24; and the `KIT-WORKFLOW-003C-review1.md` to `-review4.md` record paths. In the packet, `pre-2.7` is a marker on archived PASS entries, not on contracts. | open |
| R5 | Medium | The upgrade notes may be incomplete (WILL 2 "what changed for consumers", WILL 3). The packet shows v2.7 consumer-facing layout changes that `### Upgrading from v2.6` doesn't mention: PASS entries moved to `FEATURES.archive.json` with `passedAt`/`mergeSha`/`reviewRef`, contracts at `docs/harness/contracts/` instead of the legacy `skills/.harness/contracts/`, a `budgets` block for check 17, and a review record per PENDING_REVIEW change for check 26. The only steps given are the submodule bump and the setup script. | open |
| R6 | Medium | The whole-flow fixture shows a gate gap that the Known issues don't list. `e2e_repo` archives FX-000 as PASS with `mergeSha` set to 40 zeros (not a real commit) and a `reviewRef` file that holds only a heading (no header, Context or Verdict), and `e01/expect` requires `PASS  PASS records` on that. A PASS record is accepted on format and file existence alone. The gate code is out of scope here, but the release notes present PASS records as proof-carrying and should say this. | open |
| R7 | Low | Neither `FEATURES.json` hunk touches the KIT-WORKFLOW-003D entry, yet the impact map lists "003D note" and WILL 4 says "marked deferred". The evidence says it "stays FAIL with its deferred note", but the packet doesn't show the note. If the note already existed at base, the impact map overstates the change. If it didn't, D1 is unmet. | open |
| R8 | Low | The RED failed at setup (missing `e2e_repo` helper), which is the import-error shape that template §9 treats as a finding. The contract's reason (no gate code changed, so no assertion RED is possible) is stated and reasonable. Still, there's no run showing `e02`'s check-26 assertion failing for the right reason before green, for example e01's expect run against the no-review state. | open |
| R9 | Low | The timing doesn't add up. The BASELINE window (14:39:11-14:45:21, "only the 003C PASS record changed") contains the RED run at 14:41:22, which had both e2e cases written, and nothing says whether these ran in separate checkouts. GREEN gives one timestamp (14:59:17) for four full suite runs, which took about 6 min each at baseline, plus shellcheck and the self-test, only 18 min after RED. The evidence should give each run's start, end and exit, or say the runs were parallel or in separate worktrees. | open |
| R10 | Low | The fixture's `tests/run.sh` is a stub that always prints `fixtures: 1/1 passed` and exits 0, so `PASS  verify command for FX-001 ... exited 0` in e01 can't fail. Nothing in the e2e cases shows `--run-verify` catching a failing verify command. `--prove` also has no P-n to act on, as far as the packet shows. | open |
| R11 | Low | AC-3 is marked Pass, but the contract's toolchain line names macOS `sh` (bash 3.2), and that run is deferred to the post-PR CI job. "sh" and "dash" are the same shell on Linux, so the "four ways" count includes three distinct shells. This is disclosed, but AC-3 should read Pass (Linux) with macOS pending. | open |
| R12 | Low | AC-2's observable says "check 25 passes", but the evidence ran `harness_findings.py check` directly, not the gate. The real-repo gate (checks 14, 15, 25, 26) has not run on this branch at all. The evidence calls the strict gate with this review a "post-merge" check, but it is a pre-merge gate step (check 26 and CI must be green before the merge). | open |
| R13 | Low | Contract WILL 2 asks for the CHANGELOG "by slice". The v2.7.0 section is grouped by category (checks, scripts, upgrade, deferred, known issues) and maps nothing to slices. The contract also still shows Branch "Proposed" and Blocking questions 1-2 open, while only STATE.md records the branch as confirmed. | open |

## Contract compliance (§0)

**Profile:** `service` (code under test is the gate; CHANGELOG and README are docs).

**Scope WILL**
1. End-to-end fixture: **Partial**. e01 and e02 exist, and e02 is a real non-vacuity guard for check 26 ("1 failure(s), 0 skipped" with check 26's FAIL). The findings ledger the contract names is not in the fixture (R1), and the fixture doesn't show that each check runs (R2).
2. CHANGELOG.md: **Partial**. It names checks 14-26, the three scripts, onboarding, all five deferred items and six known issues. It is not "by slice" (R13), some claims are unsupported (R4), and the consumer changes are incomplete (R5).
3. Version bump: **Met**. README says "Kit v2.7", and the Upgrade section links the CHANGELOG, which holds the steps (completeness: R5).
4. Records: **Partial / unverifiable**. The 003C PASS is archived with the 40-hex merge SHA and reviewRef. STATE.md is updated. KIT-RELEASE-027 is set to PENDING_REVIEW. The ledger events are not in the packet (R3). The 003D deferred note isn't shown (R7).

**Scope will NOT:** respected. Nothing is tagged or pushed ("Committed locally for review; never pushed from here"). There is no daily review, F16 or F2 work, and no product-repo onboarding. No gate code changed.

**Impact map vs diff:** every file in the diff is in the map. Two mapped files are absent from the packet. The review record is expected to be absent. The findings ledger is disclosed in the evidence but misdescribed by the packet's diff header (R3). There are no amendments.

**Success criteria**
- AC-1: **Pass with gaps.** The evidence row has exit 0 and the expected lines, and e02 proves check 26 is live. The "every check runs" part is unproven (R1, R2, R10).
- AC-2: **Partial.** The CHANGELOG and README parts are present (accuracy: R4, R5). The ledger part can't be tested from the packet (R3), and the gate's check 25 was not run (R12).
- AC-3: **Pass on Linux.** macOS is pending (R11).

**Gate artifacts:** BASELINE 296/296 is recorded. RED is recorded, real and non-zero, but setup-shaped, with a stated reason (R8). GREEN is 298/298 = 296 + 2 new, so the counts match the baseline. The timing is unexplained (R9).

**VERIFY / gate ran:** `bash tests/run.sh e2e` is reported green. I could not rerun it because the helpers `ev_base`, `rv_change`, `rv_ok`, `budgets` and `archive` are not in the packet. In a dash scratch run, the `awk` impact-map rewrite in `e2e_repo` behaves as intended: it inserts the `[GROUNDED]` README row and drops the `new` README row. `verify-harness.sh` on the real branch and in CI has not run yet (R12).

**Evidence honesty:** the deferrals are stated openly, including CI, `--merged`, macOS, and the strict gate with this review. The ledger omission is disclosed in the AC-2 note. I found no claim presented as having run that the evidence admits ran later. The weak points are the single GREEN timestamp (R9) and calling a pre-merge gate step "post-merge" (R12). Commit messages are not in the packet, so attribution was not checked here. `publish-verify.sh --branch` covers it before the push.

## Intent

This slice closes ERD-KIT-027 as v2.7. It adds a fixture that walks one assignment through every artifact the gate checks, proves the gate fails without the independent review, and adds release notes, the version bump and the bookkeeping (003C PASS, ledger resolves, carried Lows, 003D left FAIL). The working assumption is that green on a fixture built "by adding what each failure asked for" equals "every check runs and passes". That assumption is weak where a check is silent or vacuous on missing inputs (R1, R2, R6, R10).

## Finding details

#### R1: e2e fixture has no findings ledger
**Severity:** Medium
**Location:** `tests/lib.sh` `e2e_repo`; `tests/fixtures/e2e/e01-*/expect`
**Problem:** WILL 1 lists "findings ledger" as part of the whole-flow state. Nothing in `e2e_repo` writes one, and the evidence's list of what the fixture holds omits it.
**Why it matters:** check 25 is one of the new v2.7 checks, and the release's done signal says it runs and passes in the whole flow. Without a ledger it is either silent or vacuously passing.
**Suggested fix:** record at least one finding with `harness_findings.py record` (and resolve one) in `e2e_repo`, then assert `PASS  findings ledger (...)` in e01's expect. Or, if `ev_base` or `rv_ok` already creates a ledger, say so in the evidence and assert the line.

#### R2: "every gate check runs" not asserted
**Severity:** Medium
**Location:** `tests/fixtures/e2e/e01-assignment-whole-flow-green/expect`
**Problem:** only four check lines are asserted, and the rest is inferred from the absence of FAIL, WARN and SKIP.
**Why it matters:** a check that silently no-ops would pass the release fixture, which is exactly what AC-18 is meant to rule out.
**Suggested fix:** add a `line=PASS  <check>` for each of checks 1-26 (or assert the count of PASS lines), and paste e01's full gate output into the evidence.

#### R3: findings ledger omitted from the reviewed diff
**Severity:** Medium
**Location:** `docs/harness/reviews/findings.events.jsonl`; the packet's diff header
**Problem:** a file in the impact map and in AC-2 is not in the packet, and the header misstates what was left out.
**Why it matters:** this review certifies a tree containing eight ledger events I couldn't read. Check 25 enforces only structure and append-only. It is data, not code, which is why this is not High.
**Suggested fix:** include the ledger's diff in `review-pack.sh` output, or give the reason for excluding it in the packet header and the evidence.

#### R4: unsupported CHANGELOG claims
**Severity:** Medium
**Location:** `CHANGELOG.md` "Upgrading from v2.6", "New gate checks"
**Problem:** the backwards-compatibility and report-only claims, the descriptions of checks 20/21/23/24, and the review-record paths have no support in the contract or the evidence.
**Why it matters:** consumers will upgrade on the strength of "v2.6 contracts keep passing".
**Suggested fix:** add an evidence row that runs the `*-v26-*` fixtures and the report-only fixture by name, and cite them, or soften the claims.

#### R5: upgrade notes incomplete
**Severity:** Medium
**Location:** `CHANGELOG.md` "Upgrading from v2.6"
**Problem:** the archive split, the `docs/harness/` location, the `budgets` block and the per-change review requirement are not listed as consumer actions.
**Why it matters:** a v2.6 repo that turns the gate to blocking will hit failures it wasn't warned about.
**Suggested fix:** list each new required file or section and say whether the gate requires it for new contracts only.

#### R6: PASS-record check accepts fake merge and empty review
**Severity:** Medium
**Location:** `tests/lib.sh` `e2e_repo` (`archive '{"id":"FX-000",...,"mergeSha":"000…0"...}'`, `FX-000.md`)
**Problem:** the gate passes a PASS record whose merge SHA is not a commit and whose review has no verdict.
**Why it matters:** an archived PASS is the kit's record of what shipped and was reviewed. This is a pre-existing gap, now enshrined by the release fixture.
**Suggested fix:** list it under Known issues and add it to the ledger. Optionally use a real commit and a valid review header in the fixture.

#### R7 to R13
**Severity:** Low (each)
**Location / problem / fix:** as given in the Findings table rows. Each is a documentation, evidence-precision or fixture-strength gap, and the fix is stated or implied in its row.

## Risk assessment

**Overall risk:** Low to Medium. No gate code changes. The risk is a release whose done signal and notes claim somewhat more than the packet proves.

**Merge recommendation:** Request changes. Scope items 1, 2 and 4 are Partial, which is contract drift. No Critical or High finding is open, and the human-only push is intact.

## Testing and operational readiness

e02 is a good guard: it asserts check 26's exact FAIL as the only failure. e01 needs to assert more lines and include a ledger. The real-branch strict gate, CI (including macOS bash 3.2) and `publish-verify.sh --branch` must still run before the merge.

## Positive observations

- e02 pins the failure count to exactly one, so the "only check 26 fails" property is actually tested.
- The evidence is candid about what is deferred, including CI, macOS and `--merged`, and the contract explains why a behavioural RED isn't possible.
- The impact-map rewrite with `awk` is portable (checked under dash in scratch), and no existing test or helper was changed.
- The deferred list matches the contract's five items exactly, and the six known issues are spelled out rather than summarised.
