# REVIEW — KIT-ONBOARD-027A

**Reviewer:** the executor (self-review). Not independent; that is slice 4. David's review of the PR is the independent one.
**Reviewed:** working tree on `feat/kit-027-s7-onboard` against `cc0ebfe`, 2026-12-19. **Verdict:** ship once the macOS CI job is green.

## §0 Contract compliance

| Item | Result |
|---|---|
| Scope 1 O1, O2, O3, O6 with human gates | Met |
| Scope 2 check 23 | Met |
| Scope 3 check 24 | Met (only with an as-is ERD, amendment 3) |
| Scope 4 more CON-13 keys refused | Met |
| Scope 5 gate mode one way | Met; a relaxation is never hidden (amendment 2) |
| Scope 6 templates and docs | Met |
| Scope 7 brownfield fixture | Met |
| Will NOT | Met: no O4/O5, no automatic ERD, no lint-config interpretation, no real repo |
| Containment, traceability, evidence, RED | Pass (checks 7, 14, 15, 8) |

## Findings

| # | Severity | Finding | Disposition |
|---|---|---|---|
| R1 | Medium | Check 23 proves a quote is in its source, not that the rule was read correctly: "should" can be harvested as "must" | Accepted; the O3 human gate reviews the as-is ERD |
| R2 | Medium | Report-only can be set by the change that first adds STATE.md, i.e. by the agent at onboarding | Intended (O6 starts report-only); every failure is still printed, and the switch to blocking is the human's |
| R3 | Medium | A human relaxing blocking → report-only must edit the default branch directly; on a protected branch that means a PR, which the gate will fail | Accepted: relaxing the gate should be rare and visible; the PR can merge under the bypass rule (slice 4 records bypasses) |
| R4 | Low | Detection is file-based: a stack declared only in a Dockerfile or a nonstandard script is missed | DETECTED says what it found; the O1 gate asks the human for anything missing |
| R5 | Low | `baseline` runs whatever command it is given; the "confirmed at O1" step is procedural, not enforced | Accepted; same trust as `--run-verify` |
| R6 | Low | F16: suite time keeps growing | Slice 8 |
