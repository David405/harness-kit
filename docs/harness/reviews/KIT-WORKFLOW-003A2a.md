# REVIEW — KIT-WORKFLOW-003A2a

**Reviewer:** the executor (self-review). Not independent; that is slice 4. David's review of the PR is the independent one.
**Reviewed:** working tree on `feat/kit-027-s3-proof` against `4baaea4`, 2026-12-19T13:20Z. **Verdict:** ship once the macOS CI job is green.

## §0 Contract compliance

| Item | Result |
|---|---|
| Scope 1–3 proof block, `prove-fix.sh`, `--prove` | Met |
| Scope 4 check 19 | Met (static diff, D4); skips while FAIL (amendment 1) |
| Scope 5 check 20 | Met |
| Scope 6 check 21 | Met; only lines added since base |
| Scope 7 docs | Met |
| Scope 8 vulnerable-service fixture | Met (real, fake, already-passing, unfixed) |
| Will NOT | Met: no manifest/threat model/findings/agent log (A2b), no runner inventory, no PR-body lint |
| Containment, traceability, evidence, RED | Pass (checks 7, 14, 15, 8) |

## Findings

| # | Severity | Finding | Disposition |
|---|---|---|---|
| R1 | High | Markers are substrings: a proof that prints "AssertionError" and exits 1 at base passes as an assertion failure | Accepted: CI reruns it where the agent can't edit output, and REVIEW 9b has the reviewer read the test |
| R2 | Medium | A repo can override the marker lists in AGENTS.md, including emptying the setup-error list | Visible in the diff; REVIEW 9b says to check the markers weren't overridden to let a proof through. Candidate: make an emptied list non-overridable (CON-13) |
| R3 | Medium | The base worktree has no dependencies (`node_modules`, virtualenvs); the proof command must set them up, or it fails as a setup error | Documented in the contract's edge cases; the safe direction (rejects, never accepts) |
| R4 | Medium | Check 19's test-name extraction is the same regex as check 12: parametrised and generated names aren't seen | Accepted (D4); `test-inventory.sh` stays the reviewer's cross-check |
| R5 | Low | Check 21 lints README and THREAT_MODEL only; a claim in a PR body or another doc isn't checked | Accepted (Will NOT); PR body lint can join slice 4 |
| R7 | Low | Check 21 is line-based: a claim wrapped over two lines with the ID on the second line is reported as uncited | Accepted: the fix is to put the ID on the claim's line; the message names the line |
| R6 | Low | An Amendments row "approves" an API removal by containing the line's text; the agent can write it | Same as scope growth (1b): visible, not approved; real approval needs D5 |
