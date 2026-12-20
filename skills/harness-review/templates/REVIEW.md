# Harness PR Review

> Run this review before merging a pull request into production, and when grading
> work at `PENDING_REVIEW`. The goal is not to find trivial style issues. The goal
> is to decide whether this change should ship.
>
> Dual purpose: (1) production merge gate for the PR diff; (2) **contract compliance**
> against the approved sprint or audit contract.

## Record header (gate check 26)

Write the review to `docs/harness/reviews/<ID>.md` and start it with this header. Copy **Base** and
**Reviewed tree** from `scripts/review-pack.sh`'s output; they tie this review to exactly the code
that merges.

- **Reviewer:** <you: agent and model, or your name>
- **Context:** fresh | human   (`self` is allowed for drafts and never passes)
- **Executor:** <who built the change>
- **Base:** <commit>
- **Reviewed tree:** <tree hash>
- **Verdict:** ship | changes | block

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| <REV-nnnn or R1> | Critical / High / Medium / Low | <what, where> | open / fixed / disputed |

> Field values are exact: `Context` is `fresh` or `human`, `Verdict` is `ship`, `changes` or `block`,
> and no `<placeholder>` is left. An **open** High or Critical (status starting with "open", however
> formatted) fails check 26 whatever the verdict. The check fails closed: a finding blocks unless its
> severity is clearly Medium or Low, or its status is clearly fixed, disputed or resolved.
>
> To record findings in the shared ledger, so the same issue found later by the daily review keeps
> its ID: write them as JSON, `[{"category": "security", "file": "src/x.ts", "symbol": "fn",
> "snippet": "<the flagged line, verbatim>", "claim": "<what's wrong>", "severity": "high"}]`
> (category: correctness, security, money-flow, data-integrity, concurrency, error-handling,
> test-gap, performance, maintainability, docs-drift), save it **outside the repo** (for example
> `$TMPDIR/findings.json`, so committing it can't move the reviewed tree), then run
> `scripts/harness_findings.py record docs/harness review:<ID> "$TMPDIR/findings.json"`. The ledger is not part
> of the reviewed tree, so recording doesn't void the review.

---

You are a Senior Staff Engineer reviewing this pull request as if you own the entire system after it merges.

Focus on correctness over style. Challenge assumptions. Review the change like the engineer who will be paged if it fails.

---

## 0. Sprint contract compliance (mandatory when a contract exists)

Before deep code review, locate and read the relevant contract:

0. **Locate the contract** — committed at `docs/harness/contracts/<ID>.md` (in the PR diff), or the
   legacy local path `skills/.harness/contracts/<ID>.md` for repos not yet moved. Read it from disk; flag tool attribution in PR title, body, or commits.
1. **Identify contract** — from branch name, commit messages, session context, or `FEATURES.json`
   (`PENDING_REVIEW` entry). Use `AUDIT_CONTRACT` for `solidity-audit`.
2. **Work-type profile** — note which profile was declared; apply only the gates that apply.
3. **Scope WILL** — list each promised item; mark **Met / Partial / Missing** with evidence from the diff.
4. **Scope will NOT** — confirm no out-of-scope work shipped; flag scope creep as a finding.
5. **File impact map** — compare contract table to actual changed files. Unexpected files or missing
   promised changes → finding. Read every **Amendments** row: an amendment that widened scope is
   allowed only with a reason and a named approver; one the human didn't approve → finding.
5a. **Traceability** — read gate check 14's output: each criterion cites a real ERD slice, its traced
   IDs exist, and every ERD requirement is covered. A criterion that traces to the wrong requirement
   (passes the gate, misses the intent) is a finding only a reviewer can catch.
5b. **Tests vs plan** — read gate checks 11-13, then run `scripts/test-inventory.sh` on the runner's
   JSON before and after the change. Every ADDED test is a planned row; every REMOVED or RENAMED one
   is explained in the evidence. A planned test that asserts something other than its Behaviour
   cell, or a fake that hides the behaviour it stands in for, is a finding the gate cannot see.
6. **Success criteria** — walk each falsifiable criterion; mark **Pass / Fail / Untested**. Quote the
   observable (command output, status + body, revert, log field, finding ID, etc.).
7. **Quality gates** — trust-boundary, partial/optional, http-api schema/envelope, solidity-build,
   code-quality gate (`CODE_QUALITY.md`: lint command recorded, violations = 0 or documented),
   solidity-audit PoCs. Mark each **Pass / Fail / N/A**.
8. **VERIFY commands** — run or confirm the contract's verify block passed; note any skipped or failing commands.
9. **Gate artifacts** — confirm the contract carries a recorded **RED** (real command, non-zero exit,
   assertion-shaped failure), a **BASELINE**, and a **GREEN** whose counts match the baseline. A
   predicted RED, or one that failed on an import error, is a finding. `N/A` is only valid when the
   sprint changed no behaviour.
9a. **Evidence** — read gate check 15: every criterion has one row in `docs/harness/evidence/<ID>.md`,
   none Fail, every Waived row explained. Rerun at least one row's command yourself and compare
   its exit and key result. A row whose command can't reproduce its result is a finding.
9b. **Proof** — run `scripts/prove-fix.sh <contract>` yourself for at least one P-n, or read its CI
   run. Then read the proof test: it fails at base for the reason the finding names, and it tests
   enough. A proof that only fails because a new file is missing is not proof (the script rejects it;
   check the markers weren't overridden to let it through).
9c. **Deliverables and findings** — read checks 18 and 22, then the files themselves: the gate knows a
   section exists, not that it says enough. A `confirmed` finding's proof reproduces it; a `suspected`
   one is not presented as fact anywhere; every `HUMAN` step is listed for the human, not ticked.
10. **Gate ran** — confirm `verify-harness.sh` exited 0 **in CI**, not only locally.

If no contract exists (hotfix, drive-by), state that explicitly and review on production-readiness only.
Retroactive contract may be required before PASS.

Contract drift (Partial/Missing scope, Failed criteria, scope creep) → **Request changes** unless
explicitly re-contracted and approved.

### Profile-aware emphasis (after §0)

| Profile | Emphasize |
|---------|-----------|
| `service` | Correctness, reliability, ops readiness |
| `http-api` | Backwards compat, validation, error envelope regression |
| `solidity-build` | Authz, upgrade/pause, economic / value-flow safety |
| `solidity-audit` | Severity calibration, false-positive risk, missing bug classes, PoC quality |
| `ops-docs` | No silent behaviour change; observability fields stable |
| `code-audit` | Evidence quality, false-positive rate, confidence and regression-risk calibration, behavioural safety of every recommendation |
| `product-erd` | Scope honesty (are the non-goals real?), decision completeness, falsifiable acceptance criteria, slice ticketability, no silent standards divergence |

Code quality is graded by the gate, not by taste: confirm `CODE_QUALITY.md` was run for
`service` / `http-api` / `solidity-build`, that the declared lint command is recorded rather than
asserted, and that any hard-limit exception names its rule, measured value, and reason. `warn`
and pre-existing findings are not grounds to request changes.

Architecture packs (e.g. hexagonal) are graded only when `AGENTS.md` / the contract opts in.

---

## 1. Understand the intent

- [ ] Read the PR description.
- [ ] Infer the problem being solved.
- [ ] Explain the architectural goal in your own words.
- [ ] Identify assumptions the author is making.
- [ ] If the goal is unclear, say so.

## 2. Verify correctness

Check whether the implementation actually solves the stated problem.

Look for:

- incorrect logic
- missing cases
- race conditions
- ordering issues
- state inconsistencies
- edge cases
- invalid assumptions
- partial implementations

Do not merely explain the code. Prove whether it is correct.

## 3. Architectural review

Evaluate whether the implementation fits the **repo's declared** architecture (see `AGENTS.md`).
Do not require hexagonal or any other pack unless the repo opted in.

Look for:

- violations of existing abstractions
- duplicated responsibilities
- hidden coupling
- leaky abstractions
- unnecessary complexity
- missing boundaries
- dependency direction problems

Suggest architectural improvements where appropriate.

## 4. Reliability

Consider production behavior under real traffic (or real chain conditions for contracts).

Check for:

- retries
- idempotency
- concurrency safety
- distributed failure modes
- partial failures
- stale data
- retries causing duplicate work
- timeout handling
- cancellation propagation

## 5. Performance

Evaluate:

- unnecessary allocations
- database queries
- N+1 problems
- repeated RPC / eth_call patterns
- locking
- serialization costs
- batching opportunities
- caching opportunities
- gas / storage growth (Solidity)

Mention expected complexity where relevant.

## 6. Database review

If persistence changed, review:

- migrations
- indexes
- uniqueness constraints
- transactional safety
- rollback behavior
- consistency guarantees
- locking implications

## 7. API review

If APIs changed, review:

- backwards compatibility
- validation
- error handling / envelope shape
- versioning
- response consistency
- naming
- HTTP semantics

## 8. Security

Look for:

- authorization gaps
- authentication issues
- secret exposure
- injection risks
- trust boundary violations
- unsafe parsing
- replay attacks
- privilege escalation
- (Solidity) reentrancy, oracle manipulation, upgrade flaws, signature pitfalls

## 9. Testing

Evaluate whether tests prove correctness.

Identify:

- missing unit tests
- missing integration / fork / fuzz / invariant tests
- missing regression tests
- flaky tests
- insufficient edge-case coverage
- (audit) missing or weak PoCs for High/Critical

## 10. Operational readiness

Check for:

- logging
- metrics
- tracing
- feature flags
- rollout strategy
- monitoring
- alerting

Would you be comfortable deploying this at 2am?

## 11. Maintainability

Complexity, length, coupling, duplication, magic values and naming limits are graded by the
**code-quality gate** (`CODE_QUALITY.md`) — do not restate or re-litigate its thresholds here.
This section covers what the gate cannot measure:

- conceptual clarity — does the design explain itself?
- future extensibility, and whether the seams are in the right places
- documentation and comments: present where intent is non-obvious, absent where the code is clear
- consistency with how the rest of this repo solves the same problem

Will another engineer understand this six months from now?

## 12. Risk assessment

### Overall risk

- Low
- Medium
- High
- Critical

### Merge recommendation

- Approve
- Approve with minor changes
- Request changes
- Block

Explain why.

## 13. Findings

Every issue is a **row in the Findings table** at the top (ID, severity, one line, status); gate
check 26 reads only that table, and fails a `### Critical:` / `### High:` heading used instead. Give
details under `## Finding details`, one `#### <ID>: <short title>` per finding, with:

**Severity:** Critical / High / Medium / Low (the same word as in the table)

**Location:** `<file>` and `<function>`

**Problem:** One concise paragraph.

**Why it matters:** Explain the production impact.

**Suggested fix:** Give a practical recommendation.

## 14. Positive observations

Highlight good engineering decisions, including:

- clean abstractions
- good tests / PoCs
- thoughtful architecture
- performance improvements
- elegant simplifications

## Review output template

```md
# PR Review

## Contract compliance (§0)

<Met / Partial / Missing summary; VERIFY result; profile.>

## Intent

<Architectural goal, problem being solved, and key assumptions.>

## Finding details

#### <ID>: <short title>

**Location:** <file and function>

**Problem:** <one concise paragraph>

**Why it matters:** <production impact>

**Suggested fix:** <practical recommendation>

## Risk assessment

**Overall risk:** Low / Medium / High / Critical

**Merge recommendation:** Approve / Approve with minor changes / Request changes / Block

<Explain why.>

## Testing and operational readiness

<What proves correctness, what is missing, and deployment concerns.>

## Positive observations

<Good engineering decisions worth preserving.>
```
