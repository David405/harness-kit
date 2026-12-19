# REVIEW — KIT-WORKFLOW-003A1c

**Reviewer:** the executor (self-review). Not independent: that arrives in slice 4; David's review of the PR is the independent one.
**Reviewed:** working tree on `feat/kit-027-s1c-evidence` against `8b2de03`, 2026-12-19T10:25Z. **Verdict:** ship once the macOS CI job is green.

## §0 Contract compliance

| Item | Result |
|---|---|
| Scope 1 EVIDENCE template (Criteria, Log) | Met |
| Scope 2 check 15 | Met: every failure mode and both skips fixture-tested |
| Scope 3 PASS fields | Met, for v2.7 ledgers (amendment 1) |
| Scope 4 ledger split; checks 2 and 10 | Met: check 10 reads the archive; check 2 unchanged (PENDING_REVIEW is never archived) |
| Scope 5, 6 checks 16, 17 | Met: WARN, FAIL under `--strict`, SKIP when undeclared |
| Scope 7 AC-9 / `--run-verify` | Met; CI passes the flag |
| Scope 8 dogfood | Met: kit ledger split; this evidence passes check 15 under `--strict` |
| Scope 9 checkout@v5 | Met |
| Scope 10 docs | Met |
| Will NOT | Met: no F1/F4/F6 fixes, no consumer changes, row commands not rerun by the gate |
| Impact map + amendments vs diff | Pass (check 7) |
| Traceability | Pass (check 14, 9 criteria) |
| Evidence | Pass (check 15, 9 rows) |

## Findings

| # | Severity | Finding | Disposition |
|---|---|---|---|
| R1 | High | Check 15 proves a record exists and claims success, not that it's true: the agent writes the rows. `--run-verify` reruns one command per feature in CI; the other rows are only as good as the reviewer's spot-check (§0 step 9a) | Accepted, as the threat model states; slice 3 (proof base/head) and slice 4 (independent review) close more of it |
| R2 | Medium | `--run-verify` runs the ledger's verify command from the PR's own FEATURES.json. A PR can change that command to something that always passes | Visible in the diff; check 7 requires FEATURES.json to be declared. A rule that verify may not weaken (e.g. narrower fixture filter) is a candidate for slice 3 |
| R3 | Medium | Check 1's PASS fields are shape checks: `mergeSha` isn't verified to be a merge commit on the default branch, and `reviewRef` is any existing file | Accepted for now; verifying `mergeSha` reachability is cheap and could join F4/F6's contract |
| R4 | Low | Adoption (amendment 2) lets the PR that creates the archive mark anything `pre-2.7` | Accepted: it happens once per repo and the whole list is in that PR's diff; at ONBOARD (slice 7) David signs that list off |
| R5 | Low | Check 16 uses the first commit on base that added the contract; a contract renamed after merge restarts the clock | Accepted |
| R6 | Low | The kit's own budgets (7 days, 150 lines) are the kit-as-a-repo's declaration, not defaults for consumers. Someone could copy them as defaults | README and the AGENTS template say the kit ships none |
| R7 | Low | macOS (bash 3.2) for the new code is proven only by the CI job | Confirm on the PR |
