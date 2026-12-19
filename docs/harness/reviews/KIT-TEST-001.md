# REVIEW — KIT-TEST-001

**Reviewer:** the executor (self-review). Not independent; David's review of the PR is the independent one.
**Reviewed:** working tree on `feat/kit-027-s2-test-plan` against `20afcb0`, 2026-12-19T09:35Z. **Verdict:** ship once the macOS CI job is green.

## §0 Contract compliance

| Item | Result |
|---|---|
| Scope: test-plan skill + TEST_PLAN + SUITE_REVIEW | Met |
| Scope: `scripts/test-inventory.sh` | Met (Jest/Vitest, go, pytest; others SKIP) |
| Scope: checks 11, 12, 13a, 13b | Met; every pass/fail/skip path has a fixture |
| Scope: AGENTS template Tests block, sprint-contract, REVIEW §0 5b, README | Met |
| Will NOT | Met: no checks 15–17, no F1/F4/F6 fixes, no pandapay-be changes |
| Impact map + amendments vs diff | Pass (check 7) |
| Traceability | Pass (check 14, 9 criteria) |
| Tests vs plan | N/A for this contract (gate fixtures), declared |

## Findings

| # | Severity | Finding | Disposition |
|---|---|---|---|
| R1 | Medium | An `Exception:` is "approved" when any Amendments row mentions an exception. The agent can write that row, as with scope growth in 1b: over-budget becomes visible, not approved | Accepted; reviewer reads the approver; real approval needs D5 |
| R2 | Medium | Test-name extraction is regex over added lines: names built at runtime (`it.each`, template interpolation, parametrised pytest) aren't matched to the plan, and a test whose name is changed by editing one line shows as new | Accepted; inventory (runner output) is the reviewer's cross-check |
| R3 | Low | The pytest `--json-report` parser has no fixture; Go and Jest do | Add a fixture in slice 1c, or remove the parser |
| R4 | Low | A skip passes with any `ABC-123`-shaped ID on its line; the ID isn't checked against FEATURES.json | Accepted for now; check against the ledger when slice 1c adds runnable verify fields |
| R5 | Low | `fit(` is flagged as a focused test even where it's an ordinary function name (e.g. ML code in a test) | Accepted; rare, and the message names the file |
| R6 | Low | Budgets count planned rows, not tests in the diff; plan membership keeps the two equal for added tests | Accepted |
| R7 | Low | macOS (bash 3.2) for the new code is proven only by the CI job | Confirm on the PR |
