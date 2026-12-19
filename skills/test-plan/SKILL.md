---
name: test-plan
description: >-
  Plans a contract's tests before any are written — one row per test with its level,
  the behaviour it proves, the criterion it traces to, and whether it is a behaviour or
  a proof case — inside the repo's declared test layout and budget. Gate checks 11-13
  hold the change to the plan. Use when writing a sprint contract's Tests-first section,
  when a change adds or removes tests, or for the periodic suite review.
---

# Test plan

> Kit-owned. Edit in the harness-kit repo, not in the consumer repo.

**The plan comes before the tests.** A test that is not in the plan is scope the human never
approved, so the gate fails it (check 12). The plan is a `## Test plan` section in the sprint
contract, using `templates/TEST_PLAN.md`.

## Where it sits in the loop

`CONTRACT → **TEST PLAN** (inside the contract) → HUMAN APPROVES → EXECUTE (RED, then GREEN) → VERIFY`.
The human approves the plan with the contract. Changing it later is an amendment.

## Precedence (ERD-KIT-027 CON-12/13)

1. **The human's instruction** for this contract.
2. **The repo's conventions**: the ```` ```tests ```` block in its `AGENTS.md`, written at ONBOARD from
   what the repo already does (where tests live, how many it keeps, how it fakes things).
3. **The kit defaults** below, only where the repo says nothing.

Not overridable by a repo or a plan: focused tests (`.only`, `fit`), skips without a ledger ID, and
the plan itself (check 13a, and check 12's plan membership). A Tests block that tries is refused
with `non-overridable: …` and fails the gate.

## Kit defaults (overridable in the Tests block)

| Key | Default | Meaning |
|---|---|---|
| `roots` | `test/unit test/integration test/e2e test/live test/support` | where test files go (check 11). Go `_test.go` and Rust `tests/` are allowed where the language puts them |
| `budget.behaviour` | `12` | behaviour cases per contract (check 12) |
| `budget.e2e` | `5` | of which end-to-end |
| `budget.integration` | `4` | of which integration |
| `mocking.module-path` | `banned` | `jest.mock('../x')` / `vi.mock('./x')` (check 13b); `allowed` turns it off |

Budgets are David's recorded exception to CON-2 ("the kit ships no thresholds"). Going over needs
an `Exception:` line in the plan **and** an Amendments row recording who approved it.

## Writing the plan

1. **One row per test**, before any test file exists. Columns: ID · Level · Behaviour · Traces to ·
   Kind · Stand-ins · Why this level. The Behaviour cell is the test's name, as the runner will print
   it; check 12 matches added tests against it.
2. **Kind** is `behaviour` (counts against the budget) or `proof` (shows a criterion end to end for
   review; counted separately, still planned).
3. **Each criterion gets one test, and at most two more**. Fewer, better tests over a wall of cases.
4. **The lowest level that proves it.** Unit unless the behaviour lives in the wiring; then
   integration; e2e only for a user-visible flow.
5. **Stand-ins: fakes over mocks.** A fake is a small working version (an in-memory store, a
   recording sender, a local HTTP server). Use the real data source where a fake would hide the
   behaviour (queries, migrations, constraints). Name each stand-in in the row.
6. **No product tests?** Write `Test plan: N/A — <reason>` instead of a table (docs, gate fixtures).

## After the change: inventory

`scripts/test-inventory.sh before.json after.json` diffs the runner's own JSON output (jest/vitest
`--json`, `go test -json`, pytest `--json-report`) and prints ADDED / REMOVED / RENAMED. The reviewer
compares it with the plan (REVIEW §0). An unsupported runner prints SKIP with the reason; record
that in the evidence rather than counting by hand.

## Periodic suite review

`templates/SUITE_REVIEW.md`, run with the code audit: slow, flaky, duplicate and never-failing
tests, skips past their ledger date, and stand-ins that drifted from the real thing.

## Gate checks

| Check | What fails |
|---|---|
| 11 test layout | a new test file outside the roots |
| 12 test plan | a new test not in the plan; over budget without an approved Exception |
| 13a focused/skipped | `.only`/`fit`/`fdescribe`; a skip with no ledger ID on the line; a Tests block overriding either |
| 13b module-path mocking | `jest.mock`/`vi.mock` of a relative path, unless the Tests block allows it |

Checks 11-13 apply to v2.7 contracts (a criteria block); 11-12 need a Test plan section. Others skip
with the reason printed.
