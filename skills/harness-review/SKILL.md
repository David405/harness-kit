---
name: harness-review
description: >-
  Reviews a pull request as a production merge gate, starting with contract
  compliance: scope met or missing, impact map versus changed files, each success
  criterion pass or fail, quality gates, then correctness, architecture, reliability,
  performance, security, testing and operational readiness. Use when reviewing a PR,
  grading work at PENDING_REVIEW, or when the user asks whether a change should ship.
---

# Harness review

> Kit-owned. Edit in the harness-kit repo, not in the consumer repo.

Decide whether this change should ship. Correctness over style.

## When to use

- **After every contract execution** — once VERIFY is green, before staging or reporting done
- Reviewing a PR, or grading a feature sitting at `PENDING_REVIEW`
- When the user asks whether a change should ship

## Order matters

**§0 contract compliance first**, before any code reading: locate the contract, note the profile,
walk Scope WILL and will NOT, compare the impact map to the actually changed files, mark every
success criterion Pass / Fail / Untested with the observable quoted, then the quality gates.

Contract drift — partial or missing scope, failed criteria, scope creep — is **request changes**
unless it was explicitly re-contracted.

If no contract exists, say so plainly and review on production readiness alone.

## Fresh context (gate check 26)

The agent that built a change does not review it. Its judgement is what the review is checking.

1. The executor finishes everything first (evidence, FEATURES, STATE): any later change moves the
   reviewed tree, and the review no longer covers what merges.
2. **Commit the change** (locally; nothing is pushed). `scripts/review-pack.sh <contract>` refuses a
   dirty working tree, so the packet is exactly what will merge and no stray notes leak in. It writes
   the **packet**: review instructions and template, the
   contract, the evidence, AGENTS.md and the diff. That's all the reviewer gets: never the builder's
   conversation, notes or reasoning. The diff is from the merge base, so commits added to the base
   later don't show up as this change's. It prints **Base** and **Reviewed tree**.
3. A reviewer who took no part (a new session, a subagent given only the packet, or a person)
   writes `docs/harness/reviews/<ID>.md` with the record header from `templates/REVIEW.md`.
4. Check 26 passes only when `Context` is `fresh` or `human`, `Reviewer` differs from `Executor`,
   `Reviewed tree` equals the change as it stands, the verdict is `ship`, and no High or Critical
   finding is open. If the reviewer asks for changes, fix them and review the new tree.

**Bypass rule.** On a repo where the author can't approve their own PRs, every merge bypasses human
approval. So check 26 runs on every PR in CI, with `--strict`, against the PR's head (not GitHub's
merge ref). Require the `verify` status check in branch protection, so a merge past a red check
shows in the audit log.

**What check 26 covers, exactly.** It runs for the **active contract** (STATE.md or `--contract`) when
it is a v2.7 contract whose feature is **PENDING_REVIEW**. Otherwise:
- FAIL feature, feature not in the ledger, or pre-2.7 contract: it prints SKIP, which `--strict` fails;
- no active contract: the contract checks skip, which `--strict` fails;
- feature already PASS at base: passes only if the change touches nothing but bookkeeping (FEATURES,
  STATE.md, evidence, reviews); any other file fails, so pointing STATE.md at an old PASS contract
  can't carry new work past review;
- feature set to PASS **in this change**: passes only for a bookkeeping-only change (recording a PASS
  after merge); with any other file it fails. PASS is recorded after merge, by a human.

Accepted limit: a PR that edits the gate itself (`scripts/`) is checked by the edited gate, so it can
pass check 26 by weakening it. Such a change is visible in the diff a reviewer reads, and CI runs the
gate from the PR head on purpose; the human merging it is the check. A renamed file counts at its old
path too (`--no-renames`), so moving work into `evidence/` doesn't make it bookkeeping.

**Base** must be the merge base of the change with the gate's base, not any ancestor.

So a PR passes CI without an independent review only if none of its contract checks apply and CI isn't
strict. The kit's CI is strict. If master moves after a review, rebase and review the new tree.

The gate can't prove who wrote a record. It proves the record names someone else, approves, and
covers exactly what merges. Identity-backed review needs the agent to have its own account.

## Rules that matter

- Apply only the gates the declared profile puts in force; mark the rest N/A.
- Architecture packs are graded only where `AGENTS.md` opts in.
- Code-quality limits are graded by `code-quality-gate`, not re-litigated here.
- The executor sets `PENDING_REVIEW`. **`PASS` is human-only.**

## Form

`templates/REVIEW.md`
