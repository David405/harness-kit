# REVIEW — KIT-WORKFLOW-003A1a

**Reviewer:** the executor (self-review). **Not independent:** the fresh-context reviewer arrives in slice 4 (KIT-WORKFLOW-003B). David's review of the PR is the independent one.
**Reviewed:** working tree on `feat/kit-027-s1a-gate-tests-state` against `0b2c0b7`, 2026-12-18T05:34Z. **Verdict:** ship once the macOS rerun is green (R6), with the human steps below.

## §0 Contract compliance

| Item | Result | Evidence |
|---|---|---|
| Scope 1 characterization first | Met | BASELINE 30/30 against the gate at 0b2c0b7, before any gate edit |
| Scope 2 CI runs fixtures | Met (local) | `harness.yml` step with runner self-test; confirm on the PR's CI run |
| Scope 3 state resolution | Met | Order `$HARNESS_DIR` → `docs/harness` → `skills/.harness` → `.harness` (amendment 1) |
| Scope 4 checks 6–8 in CI | Met | Strict gate on the branch: 0 skipped; `ci/check7-runs-with-committed-state` |
| Scope 5 rule and docs | Met | AC-6 grep clean except deprecated BOOTSTRAP.md |
| Scope 6 dogfood | Met | `docs/harness/` holds ERD, both contracts, evidence, this review, STATE |
| Scope 7 ledger seed | Met | 10 entries appended (ONBOARD added by the ERD amendment), 0 lines removed |
| Will NOT: no other check behaviour change | Met, one note | The three "contract is local" skip messages now read "no active contract: …". Wording only; skip/pass/fail decisions are unchanged (characterization 30/30) |
| Impact map vs changed files | Pass | Check 7 on the branch; every change declared or covered by an amendment |
| RED recorded | Pass | 5 fixtures red on expectations at 05:27:56Z, none on setup |

## Findings

| # | Severity | Finding | Disposition |
|---|---|---|---|
| R1 | High | **CODEOWNERS does nothing until branch protection requires Code Owner review.** Until that's on, an agent could change a contract in the same PR it is graded against (the v2.5 concern) | Human step: David turns on "Require review from Code Owners" for `master` in harness-kit |
| R2 | Medium | Safeguard (b), the scope-growth check, isn't built until slice 1b. Until then R1's setting is the only safeguard | Accepted; slice 1b |
| R3 | High | Gate findings F1 (predicted RED passes) and F6 (dirty `main` passes without `origin/HEAD`) are fail-open behaviours that existed before this slice | Pinned by fixtures; each needs its own contract. Recommend before slice 3, since slice 3's proof checks lean on check 8 |
| R4 | Low | AC-7 is proven locally only; CI proof needs the PR run | Confirm on publish |
| R5 | Low | The ledger's `updated` field wasn't bumped (left to avoid reformatting the file) | Accepted |
| R6 | High | The first macOS run failed 29 of 36 (F7). Linux-only verification missed a shell difference on the maintainer's own machine | Fixed (amendment 8); **not yet confirmed on macOS**: needs David's rerun or the `fixtures-macos` CI job |

No regressions found: characterization unchanged; `state/v26-legacy-layout` gives the same result on both gates; setup leaves legacy repos' state alone (checked on a fresh and a legacy temp repo).
