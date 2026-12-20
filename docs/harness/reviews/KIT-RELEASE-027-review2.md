# PR Review — KIT-RELEASE-027 (release v2.7, lean), review 2

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5), independent reviewer given only the packet
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ea4d9197c6d01649472ca885079ac3e56eca9a19
- **Reviewed tree:** 8e2adada4ec75ed621b00488d41ca54cabbb903d
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | Medium | The AC-2 evidence row gives one Exit, `0`, for three commands, one of which is "the strict gate on this branch". At the tested commit `bfabf07` there was no `docs/harness/reviews/KIT-RELEASE-027.md`: review 1's record had been kept as `-review1.md` and covered tree `cb8dfff`, and this review did not exist yet. e02 shows that this exact state (PENDING_REVIEW, no review record) makes `--strict` exit 1 on check 26. So the strict gate run at 15:21:00Z cannot have exited 0. The row quotes only that run's check-25 line. The evidence should give the gate run its own exit (1, check 26 the only FAIL) and not fold it into a 0. This is the R12 fix from review 1 not being stated accurately. | open |
| R2 | Medium | The whole-flow fixture still passes several checks on N/A or empty input, so AC-18's "every gate check runs and passes" holds only in name for them. `e2e_repo` appends `Test plan: N/A — fixture repo, no product tests` (expect: `test layout: declared N/A`, `test plan: declared N/A`), yet the same assignment adds `test/unit/test_screen.py` through `proof_test real`. That means the tests-vs-plan checks (every ADDED test is a planned row) are bypassed on exactly the case they exist for. Claims (21) runs as `claims (none added)` and mocking as `(none added)`, and the evidence admits that check 24's divergence "overrides nothing the gate enforces". e02 and e03 show only check 26 and the verify command to be live on this assignment. Review 1 R2 named check 21 as the example of a vacuous pass, and it remains one. | open |
| R3 | Medium | The upgrade notes don't say what a v2.6 repo does with the PASS entries it already has (WILL 3: "names what a v2.6 consumer must do"). `CHANGELOG.md` says "PASS entries written before v2.7 are marked `pre-2.7` in the archive and keep passing", in the passive voice, and lists "move PASS entries to `FEATURES.archive.json`" only under "For new work". The packet shows check 17 passing on "active ledger holds no PASS" (e01 expect), and in this kit someone added the `pre-2.7` markers by hand (archive `description`). A v2.6 consumer's inline PASS entries are neither moved nor marked, and the notes don't tell them to do either. | open |
| R4 | Low | The CHANGELOG describes check 17 as "AGENTS.md and the active ledger stay within the repo's declared `budgets`". The only output in the packet is `size (AGENTS.md 6/150 lines; active ledger holds no PASS)`, and the `budgets` block has only `stale-days` and `agents-lines`. The active-ledger half looks like a no-PASS rule, not a budget. The claim is unsupported, and it is probably described wrongly. | open |
| R5 | Low | Several CHANGELOG statements still have no support in the packet, and no evidence row checks them. Review 1 R4's fix (cite or run the fixtures) was applied only as rewording. The statements are: report-only mode in an onboarded repo, "only a human makes it blocking"; "the `*-v26-*` fixtures cover this"; check 23/24 apply "in a repo onboarded with `scripts/onboard.sh`" (the e2e fixture runs both, and nothing shows it is onboarded); the four 003C reviews "each found a way for code to run before the push prompt"; every PR number in the slice table except #33; "each slice's contract, evidence and review records are in `docs/harness/`" (review records began with slice 4); "the author is printed". These are unsupported, not shown wrong. | open |
| R6 | Low | `CHANGELOG.md` "Built in slices" ends "Slice 6 (the daily review) is deferred, below.", but `### Deferred to v2.8` comes above the table. This is wrong, though trivial. | open |
| R7 | Low | The Known issues don't fully match the ledger. REV-0007 is "loose option parsing; fails through a symlink; mode-only changes", but the CHANGELOG lists only "loose argument parsing in `harness_publish.py`". It drops the symlink failure and the mode-only case, and the mode-only case bears on the "has exactly the tested tree (each differing file named)" claim under New scripts. REV-0005 records behaviour ("`--head` ignored for one-parent merges"), and the CHANGELOG recasts it as a documentation gap ("doesn't say that..."). | open |
| R8 | Low | The ledger isn't reviewable as claimed. The evidence says "the 8 lines this branch appends are listed here", but the table is a paraphrase: no category, file, snippet, fingerprint or source field, and the resolve SHAs are truncated (`b7387407d0d7…`). The packet's diff header still says only "the review record left out", without the ledger (review 1 R3, only partly fixed). The impact-map row for `findings.events.jsonl` says "REV-0001/0002 fixed" and leaves out the six open events. Because the ledger is outside the reviewed tree by design, the evidence summary is the only thing a reviewer sees, so it should carry the lines verbatim. | open |
| R9 | Low | `docs/harness/STATE.md` "Last run" is stale. The KIT-RELEASE-027 line still reads "RED 0/2 (no e2e helper); ... fresh-context review next". It doesn't record review 1 (changes), amendment 1, the amendment RED (1 of 3) or GREEN 299/299, although earlier slices log each review and amendment there. | open |
| R10 | Low | This review could not rerun any evidence row (template 9a/9b). The packet lacks `ev_base`, `rv_ok`, `svc`, `proof_test`, `proof_block`, `api_surface`, `manifest`, `register`, `asis_erd`, `tm_file`, `archive`, `budgets` and the gate itself, and the evidence does not paste e01's actual gate output. AC-1's counts (for example `deliverables (3 files, 12 sections)`, `findings ledger (2 events, 1 findings ...)`) are accepted on the expect file and the evidence alone. macOS `sh` (AC-3) is likewise pending in CI. Both must be confirmed in CI on the PR before merge. | open |

## Contract compliance (§0)

**Profile:** `service` (the code under test is the gate; the CHANGELOG and README are docs). No gate code is in the diff (`scripts/` untouched).

**Scope WILL**
1. End-to-end fixture: **Met, with a gap (R2).** e01 now asserts a PASS line for every check the evidence lists (1, PASS records, 2, 3, skills, rules, 6, 7, 8, 14–26, test layout/plan, focused, mocking, verify command, proof P-1, 9, 10). It also asserts the green summary and `noline` FAIL/WARN/SKIP. The assignment now carries a ledger finding (`record` at base, `resolve` against the fix commit), a proof that fails at base and passes at head, an API surface (2 to 3), a manifest, a register and an as-is ERD, so review 1 R1 and R10 are fixed. e02 (no review gives check 26 as the only failure, `1 failure(s)`) and e03 (a failing verify command gives the only failure) are real non-vacuity guards. Several checks still pass on N/A or empty input (R2).
2. CHANGELOG.md: **Met, with accuracy gaps.** It has v2.7.0, checks 14–26, the scripts, upgrade steps, the slice/PR table (review 1 R13 fixed), all five contract deferrals and the known issues. The v2.6 compatibility wording is corrected (skips fail under `--strict`), and report-only is scoped to onboarded repos (review 1 R4 wording). The PASS-record known issue was added (review 1 R6 fixed; it matches the fixture's zero `mergeSha` and one-line review). Open gaps: R3, R4, R5, R6, R7.
3. Version bump: **Partial (R3).** README says "Kit v2.7" and links the CHANGELOG from Upgrade. The upgrade steps don't cover existing PASS entries.
4. Records: **Met as far as the packet shows.** The 003C PASS is archived with merge `ea4d919…` (40-hex) and reviewRef, and removed from `FEATURES.json`. KIT-RELEASE-027 is FAIL → PENDING_REVIEW. The 003D note was already at base, and the impact map now says so (review 1 R7 fixed). The ledger is per the evidence summary (8 new events; check prints `10 events, 8 findings`, which is arithmetically consistent with 2 base events + 6 open + 2 fixed), but it can't be verified line by line (R8). STATE.md is updated but stale (R9).

**Scope will NOT:** respected. Nothing is tagged or pushed ("Committed locally for review; never pushed from here"). There is no daily review, F16 or F2 work, and no product-repo onboarding. The human-only push is intact.

**Impact map vs diff:** every file in the diff is mapped: CHANGELOG, both FEATURES files, README, STATE, contract, evidence, review1, nine e2e fixture files and `tests/lib.sh`. Two mapped files are absent by design (this record and the ledger). Amendment 1 is a fix round within approved scope, with a stated reason. It adds no new scope (e03 sits under `tests/fixtures/e2e/**`), so no named approver is required.

**Success criteria**
- AC-1: **Pass per the evidence** (exit 0, the green summary, all PASS lines; e02/e03 fail as specified). I could not rerun it (R10), and the strength concern is R2.
- AC-2: **Pass on content, with an evidence-accuracy finding.** The CHANGELOG and README parts are present, and the ledger check prints PASS with check 25's line quoted. The Exit for the strict gate is misreported (R1).
- AC-3: **Pass (Linux)**: 299/299 four ways (three distinct shells), shellcheck clean, self-test exit 1. macOS is pending in CI, and that is disclosed.

**Gate artifacts:** BASELINE 296/296. The original RED is setup-shaped, with a stated reason. The amendment-1 RED is assertion-shaped (1 of 3: e01 missing PASS lines, e03 exiting 0), so review 1 R8 is fixed. GREEN is 299 = 296 + 3 new, matching the baseline. The timing is now explained: two runs at a time from 15:06:41Z, about 7 min each, ending 15:20:41Z, which is consistent (review 1 R9 fixed). The BASELINE/RED overlap in one checkout is explained by when the runner enumerates fixtures.

**Review 1 fixes checked:** R1, R6, R7, R8, R9, R10, R11 and R13 are fixed as claimed. R2 is fixed in its main ask (every PASS line asserted) but leaves vacuous inputs (R2 here). R3 is partly fixed (R8 here). R4 is reworded but still uncited (R5 here). R5 is partly fixed (R3 here). R12 has a gate run added but its exit misreported (R1 here).

## Intent

This slice closes ERD-KIT-027 as v2.7. It adds a fixture assignment that walks through every artifact the gate checks, two guards that the fixture can fail, release notes, the version bump and the bookkeeping. It changes no gate behaviour. Its main assumption is that "green on e01 with every PASS line" equals "every check runs and passes". That holds for most checks, and for a few it holds only because the fixture gives them nothing to check (R2).

## Finding details

#### R1: strict-gate exit misreported in AC-2's row
**Severity:** Medium
**Location:** `docs/harness/evidence/KIT-RELEASE-027.md`, Criteria table, AC-2 row
**Problem:** The row's Command column includes "the strict gate on this branch" and its Exit is `0`. At `bfabf07` no review record `KIT-RELEASE-027.md` existed, and e02 shows that state fails check 26 with exit 1.
**Why it matters:** An evidence row's Exit is what the gate and the human trust. A 0 that covers a command that exited 1 is the kind of claim the harness exists to prevent.
**Suggested fix:** Split the row, or state "strict gate: exit 1, check 26 the only FAIL (no review yet); check 25 PASS (…)".

#### R2: N/A and empty inputs in the whole-flow fixture
**Severity:** Medium
**Location:** `tests/lib.sh` `e2e_repo` (the `Test plan: N/A` printf; `proof_test real`); `tests/fixtures/e2e/e01-*/expect`
**Problem:** The assignment adds a unit test while declaring that it has no product tests, and it adds no doc claim, so the test-plan and claims checks pass without examining anything.
**Why it matters:** AC-18 is the release's done signal, "every gate check runs and passes". The tests-vs-plan check is the one that matters most for an assignment that adds a test.
**Suggested fix:** Give FX-001 a real test plan row for `test/unit/test_screen.py` and a declared test layout. Add one cited claim to the README. Assert the resulting non-N/A PASS lines.

#### R3: upgrade steps for existing PASS entries
**Severity:** Medium
**Location:** `CHANGELOG.md` "Upgrading from v2.6"
**Problem:** The notes don't tell a v2.6 consumer to move existing PASS entries into `FEATURES.archive.json` with `"evidence": "pre-2.7"`, or say whether inline PASS entries fail check 17 or the PASS-records check.
**Why it matters:** The first `--strict` run after an upgrade may fail on entries the notes imply are already handled.
**Suggested fix:** Add an explicit step: move each existing PASS entry to the archive and mark it `"evidence": "pre-2.7"`. Cite the fixture that covers it.

#### R4 to R10
**Severity:** Low (each)
**Location / problem / fix:** As given in each Findings row. They are release-note precision (R4–R7), evidence and ledger reviewability (R8, R10) and state hygiene (R9). The fix is stated or implied in the row.

## Risk assessment

**Overall risk:** Low. No gate code changes, and the push stays human-only. The risks are an evidence row that overstates one exit, a release fixture that is weaker than its claim for a few checks, and upgrade notes that may leave a v2.6 consumer failing `--strict`.

**Merge recommendation:** Request changes. There is no Critical or High finding. Three Medium findings are each a small edit (the evidence row, the fixture's test plan and claim, one upgrade step), but WILL 1 and WILL 3 are not fully met as written, and one evidence row is inaccurate.

## Testing and operational readiness

What proves correctness: e01's full PASS-line list with `noline` FAIL/WARN/SKIP, plus e02 and e03 as live failure guards, run 299/299 on three Linux shells. Still missing before merge: the macOS `sh` CI job, the strict gate on the real branch with this review (check 26), and `publish-verify.sh --branch`.

## Positive observations

- e02 and e03 pin the failure count to exactly one, so each guard proves its own check is live and nothing else broke.
- The rebuilt `e2e_repo` reuses existing helpers rather than inventing new fakes, and it puts a real `record` then `resolve` through the ledger and a real base-fails/head-passes proof through `--prove`.
- The amendment-1 RED is a genuine assertion failure against the previous helper.
- The evidence now explains the parallel run timing, the BASELINE/RED overlap and the macOS gap, and the CHANGELOG states the PASS-record form-only gap openly.
