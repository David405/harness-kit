# PR Review — KIT-RELEASE-027 (release v2.7, lean), review 3

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5), independent reviewer given only the packet
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ea4d9197c6d01649472ca885079ac3e56eca9a19
- **Reviewed tree:** 0e7b04c245ae3cebbf62aabe72d0426bd3ec050a
- **Verdict:** ship

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | Low | The evidence overstates how much of e01 runs on real input. `docs/harness/evidence/KIT-RELEASE-027.md` ("e01's gate output") names only module-path mocking and check 24 as trivially true and says "Every other check runs on real input". In e01, check 16 (`stale review (no PENDING_REVIEW merged more than 7 days ago)`) also has nothing to check, because FX-001 is not merged. Check 19 (`changed tests (none)`) has no changed, skipped or deleted test to examine either (the proof test is added, not changed). The STATE inbox line is probably empty-input too. No guard (e02, e03) shows these checks are live on this assignment. | open |
| R2 | Low | The AC-2 evidence row says "Every CHANGELOG statement about behaviour cites the fixture that asserts it." That is not true as written. Several behaviour statements in `CHANGELOG.md` cite no fixture: the descriptions of checks 14–26, the RED and `--prove` sentence under "Also:", `review-pack.sh`, `harness_findings.py`, and `publish-verify.sh`'s branch-mode list (only `publish/m01`, for the merged/author part, is cited). Review 2 R5's specific items are addressed, so the claim should be narrowed to them. | open |
| R3 | Low | Three of the eight ledger lines in the evidence (REV-0003, REV-0004, REV-0008) use `"category": "docs"`. The review template's documented category set has `docs-drift` and no `docs`. Check 25 accepts the lines, so the ledger tool does not validate category. If the fingerprint or the v2.8 daily review's dedupe uses category, a later finding of the same issue as `docs-drift` would get a new ID, which defeats "the same issue found later by the daily review keeps its ID". The events are append-only, so this can't be edited in place. Record it as a known ledger defect, or validate categories in `record`. | open |
| R4 | Low | Two release-note statements are unsupported: the intro "every slice is reviewed by someone who didn't build it" and check 26 "by someone other than the executor". The gate can check at most the record's self-declared header (`Context: fresh`, Reviewer vs Executor text, tree, verdict). It can't establish who wrote the record. In this kit the reviewers are fresh-context subagents of the same model, launched by the executor (AGENTS.md "Review"). Not shown wrong, but a consumer could read check 26 as enforcing independence. Say "a record that declares a fresh-context or human reviewer" and list that independence is not verified alongside the PASS-record form-only known issue. | open |
| R5 | Low | Some CHANGELOG statements are still unsupported by the packet (not shown wrong). Every PR number except #33 (`FEATURES.archive.json` notes are visible only for 003C). The "(hotfix after 1a)" placement of KIT-GATES-003, whose PR #27 comes after 1c's #26. "four reviews each found a way for code to run before the push prompt" (cites 003C amendment 5, not in the packet). "the agent refuses to change the mode (`onboard/c03`)": a gate fixture can show the gate refusing a mode change, not an agent refusing. | open |
| R6 | Low | The contract declares `Test plan: N/A — gate fixtures only, no product tests` while it adds three tests (`tests/fixtures/e2e/e01`–`e03`; GREEN 296 → 299). The contract itself says the kit's tests are `tests/fixtures/**`. Template §5b wants every ADDED test as a planned row and a `test-inventory.sh` before/after, and the evidence shows neither. This is the same shape review 2 R2 fixed in the fixture assignment. The three cases are described in WILL 1 and AC-1, so nothing is unplanned in substance. | open |
| R7 | Low | Amendment 2's text in `docs/harness/contracts/KIT-RELEASE-027.md` says the new test plan row and README claim make "checks 19–21's test-plan, layout and claims parts run". `CHANGELOG.md` numbers 19 as changed tests, 20 as API surface and 21 as claims, and the review template puts tests-vs-plan at checks 11–13. The amendment's check numbering is wrong for test plan and layout. | open |
| R8 | Low | Known issue REV-0007 names `harness_publish.py`, but `CHANGELOG.md` "New scripts" introduces only `publish-verify.sh` and never says it is backed by `harness_publish.py`, so a consumer can't map the issue to the tool they run. Name the user-facing script, as REV-0005's entry does. | open |
| R9 | Low | Things this review couldn't confirm. These are not ship blockers, but they must be confirmed by CI on the PR. I couldn't rerun any evidence row: the gate scripts and the helpers `ev_base`, `rv_ok`, `svc`, `proof_test`, `archive`, `budgets` and the others are not in the packet. I checked e01's 30 expected PASS lines against the pasted output (all 30 match), ran shellcheck on `e2e_repo` (clean under `-s bash`) and ran its awk rewrite under dash (correct). Still pending: macOS `sh` (bash 3.2), the strict gate on the branch with this record (check 26), and that `b738740` is the commit that fixed REV-0001/0002 (accepted from the evidence). | open |
| R10 | Low | The PASS-record gap (form-only check; e01 passes with a zero `mergeSha` and a one-line review) is listed in the CHANGELOG under "Also:" but was never recorded in the findings ledger, although review 1 R6 suggested it. As v2.8's daily review and ledger are the tracking mechanism, this gate weakness lives only in prose. The same applies to review 1 and review 2's unrecorded Lows that remain open in substance. | open |

## Contract compliance (§0)

**Profile:** `service`. The code under test is the gate, and no gate code is in the diff (`scripts/` is untouched). The CHANGELOG and README are docs.

**Scope WILL**
1. End-to-end fixture: **Met.** `e2e_repo` builds the whole assignment. At base it has an ERD slice, an approved contract with criteria and RED, a grounded impact-map row, a test plan row for the proof test, an API surface, a proof block and a deliverables manifest, plus skills, rules and budgets, an as-is ERD with a divergence, a threat model, README sections, a register, an earlier PASS with its review file, and one ledger finding. On `feat/x` it has the fix, the proof test, a new endpoint, a README claim citing F-1, the ledger resolve and a fresh-context review. e01 asserts 30 PASS lines, the green summary, and `noline` FAIL/WARN/SKIP. e02 (no review → only check 26 fails, `1 failure(s), 0 skipped`) and e03 (verify exits 1 → only failure) are real non-vacuity guards. Residual empty-input checks: R1.
2. CHANGELOG.md: **Met.** It has a v2.7.0 section with checks 14–26, the scripts, consumer changes and upgrade steps (including the v2.6 PASS-entry migration and the `--strict`-fails-skips caveat), the slice/PR table, all five contracted deferrals (daily review, generic publish script with the four 003C reviews as input, `python3 -I`, F2, F16), and known issues REV-0003–0008 matching the ledger lines, plus the PASS-record gap. Wording and support gaps are in R2, R4, R5 and R8.
3. Version bump: **Met.** The README says "Kit v2.7" and links the CHANGELOG from the Upgrade section.
4. Records: **Met.** The 003C PASS is archived (40-hex `mergeSha` `ea4d919…`, `reviewRef`, `passedAt`) and removed from `FEATURES.json`. KIT-RELEASE-027 goes FAIL → PENDING_REVIEW. 003D stays FAIL, and its note was already at base (D1). The ledger's 8 appended lines are given verbatim: REV-0003–0008 open, source `review:KIT-WORKFLOW-003C`, all low; REV-0001/0002 fixed at the 40-hex `b7387407…`. That makes 2 + 8 = 10 events and 8 findings, which matches check 25's line. STATE.md is current ("review 3 next"). Ledger category nit: R3.

**Scope will NOT:** respected. Nothing is tagged or pushed ("Committed locally for review; never pushed from here"). There is no daily review, F16 or F2 work, and no product-repo onboarding. The human-only push and tag are intact.

**Impact map vs diff:** every changed file is mapped: CHANGELOG, both FEATURES files, README, STATE, contract, evidence, review1, review2, the nine e2e fixture files and `tests/lib.sh`. The ledger and this record are absent by design, and the evidence and template line 60 explain the ledger's exclusion. Both amendments are fix rounds with no scope change, each with a reason, and "David told at relay". No scope was widened, so no named approver is needed.

**Success criteria**
- AC-1: **Pass.** Exit 0, "green (0 skipped)", and every asserted PASS line is present in the pasted output (checked line by line in scratch). e02 fails on check 26 alone.
- AC-2: **Pass.** The CHANGELOG and README content is present. The ledger holds REV-0001/0002 fixed at `b738740…` and the six Lows open. Check 25 prints PASS both standalone and inside the strict gate, whose exit is now reported separately (1, check 26 only, before this review). Overclaim: R2.
- AC-3: **Pass (Linux).** 299/299 under sh (dash), dash, `bash --posix` and a symlinked TMPDIR (three distinct shells, as disclosed). Shellcheck is clean and the self-test exits 1. macOS is pending in CI (R9).

**Gate artifacts:** BASELINE 296/296. The original RED is setup-shaped, with a stated reason. The amendment-1 and amendment-2 REDs are assertion-shaped (1/3 and 2/3, with the missing PASS lines named). GREEN is 299 = 296 + 3 new, matching the baseline. The parallel-run timing is stated and consistent (two at a time from 15:28:34Z, done at 15:40:51Z).

**Review 2 fixes checked:**
- R1 fixed: the strict-gate run has its own exit (1, check 26 only), and the row's Exit 0 now covers only the commands in its Command column.
- R2 fixed: the test plan has a real proof row (`test plan (0 behaviour + 1 proof, budget 12)`), the claims check runs on one cited claim, and test layout is `kit default roots`. Residue: R1.
- R3 fixed: there is an explicit one-change migration with `"evidence": "pre-2.7"`, and fixtures are cited.
- R4 fixed: check 17 is described as the agents-lines budget plus a no-PASS rule, matching e01's line.
- R5 mostly fixed: report-only cites `onboard/g04`, `g05`, `c03`; review records "from slice 4 on"; the author line cites `publish/m01`; the 003C reviews cite amendment 5. Residue: R5.
- R6 fixed ("above").
- R7 fixed: REV-0005 is stated as behaviour, and REV-0007 lists all three parts.
- R8 fixed: the lines are verbatim and the impact-map row names both the open and the fixed events.
- R9 fixed: STATE.md "Last run" records reviews 1 and 2 and the amendments.
- R10 partly fixed: e01's output is pasted, but rows still can't be rerun from the packet (R9 here).

**Review 1 fixes:** confirmed via review 2's check and the current diff. The ledger is in the fixture, every PASS line is asserted, e03 exists, the branch is confirmed, the 003D impact row is corrected, and the PASS-record known issue is present.

**Evidence honesty:** I found no result claimed before it ran. Future steps (CI, the strict gate with this review, `publish-verify.sh --branch`) are written as future. There are two overstatements (R1, R2).

## Intent

This slice closes ERD-KIT-027 as v2.7. It adds an end-to-end fixture assignment that drives every gate check through one realistic flow, two guards proving that the fixture can fail (missing review, failing verify command), release notes with upgrade steps, deferrals and known issues, the version bump, and the bookkeeping (003C PASS, ledger records and resolves, STATE). It assumes that "green on e01 with each PASS line asserted" equals "every check runs and passes". That now holds for nearly all checks, with the residue in R1.

## Finding details

#### R1: empty-input checks in e01 beyond the two named
**Severity:** Low
**Location:** `docs/harness/evidence/KIT-RELEASE-027.md` ("Still trivially true…"); `tests/lib.sh` `e2e_repo`
**Problem:** Checks 16 and 19 (and likely the STATE inbox) pass with nothing to examine, but the evidence says every check other than mocking and check 24 runs on real input.
**Why it matters:** AC-18's "every gate check runs" is the release's done signal, and the evidence should say exactly where it is nominal.
**Suggested fix:** List 16, 19 and the inbox as trivially true. Optionally give FX-000 a PENDING_REVIEW-era merge date, or add a renamed test with an evidence explanation.

#### R2: "every behaviour statement cites a fixture" overclaim
**Severity:** Low
**Location:** evidence AC-2 row; `CHANGELOG.md` "New gate checks", "New scripts"
**Problem:** Many behaviour statements cite no fixture.
**Why it matters:** An evidence sentence that a reader can't trust weakens the whole row.
**Suggested fix:** Narrow it to "each upgrade and compatibility statement cites a fixture", or add fixture names per check.

#### R3: non-canonical ledger category
**Severity:** Low
**Location:** `docs/harness/reviews/findings.events.jsonl` REV-0003, REV-0004, REV-0008 (as quoted in the evidence)
**Problem:** `docs` is not in the documented set, which has `docs-drift`.
**Why it matters:** It may cause duplicate IDs once the daily review dedupes by fingerprint and category.
**Suggested fix:** Validate category in `harness_findings.py record`, and add a ledger note or known issue for these three.

#### R4: independence of check 26 overstated
**Severity:** Low
**Location:** `CHANGELOG.md` intro and the check 26 bullet
**Problem:** The gate reads a declared header and cannot establish authorship.
**Why it matters:** A consumer may rely on the gate for reviewer independence, which the process (not the gate) provides.
**Suggested fix:** Reword the two statements and add a known issue.

#### R5 to R10
**Severity:** Low (each)
**Location / problem / fix:** As given in each Findings row.

## Risk assessment

**Overall risk:** Low. No gate code changes, and the push and tag stay human-only. The remaining issues are precision in the evidence and release notes, one ledger data nit, and CI confirmations.

**Merge recommendation:** Approve with minor changes. All four WILL items are Met, AC-1 to AC-3 pass on the evidence (AC-3's macOS part in CI), and no Critical, High or Medium finding is open. The Lows can be fixed in a follow-up or before the tag.

## Testing and operational readiness

What proves correctness: e01's 30 asserted PASS lines with `noline` FAIL/WARN/SKIP, and e02 and e03 as single-failure guards, run 299/299 on three Linux shells. Still needed before merge, in CI on the PR: the fixtures-macos job (bash 3.2) and the strict gate with this record present.

## Positive observations

- e02 and e03 each pin the failure count to one, so each guard proves its check is live and that nothing else regressed.
- The assignment reuses the existing helpers and puts a real `record` → `resolve` through the ledger and a real base-fails/head-passes proof through `--prove`.
- Three review rounds' findings are traced into amendments with matching assertion-shaped REDs, and the evidence now carries the ledger lines verbatim and the full e01 output.
- The CHANGELOG's v2.6 migration section is concrete (one change, the marker rule, the strict-mode consequences), and each step cites a fixture.
