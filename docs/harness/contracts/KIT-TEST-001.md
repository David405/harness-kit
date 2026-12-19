# SPRINT CONTRACT — KIT-TEST-001: `test-plan` skill (tests a human can review)

**Version:** 0.3 (2026-12-18). **Status:** APPROVED 2026-12-19 (David: "Yes, proceed"; branch `feat/kit-027-s2-test-plan` confirmed). Substance approved 2026-12-17 (v0.2, D1–D9); v0.3 aligns it with ERD-KIT-027 (Amendments).
**Repo:** `David405/harness-kit`, after slice 1b merges. **Runs:** 1a → 1b → **this** → 1c (David, 2026-12-18).

## Work-type profile (required)

- [x] `service`: gate checks 11–13 and `test-inventory.sh` are code with fixture tests; the skill and templates are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh testplan`.

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 2. Inherits done signals **AC-10** (test-plan skill and checks 11–13) and **AC-20** (repo conventions override kit defaults; non-overridable controls refused).
- **Inherited rules:** CON-1 to CON-13. This slice actively satisfies **CON-2** (via the recorded exception below), **CON-5** (contracts without a test plan skip checks 11–12 with a reason), **CON-6** (fixtures), **CON-12/13** (precedence).

## Problem

The kit makes tests *exist* (TDD, RED/BASELINE/GREEN, check 8) but says nothing about where they live, which kind to write, what to replace with a stand-in, or how many. Two Afropanda repos show the difference:

| | pandapay-be | whatsapp-intents-checkout |
|---|---|---|
| Layout | unit specs beside the code in `src/`; everything else flat in `test/` | `unit_test/` mirroring `src/`; `functional_test/` one file per ledger ID; `adversarial_test/`; opt-in `*.live.test.ts` |
| Levels | 13 of 65 "e2e" suites never touch HTTP | one runner project per level |
| Stand-ins | hand-written `jest.fn()` objects copied across files | **fakes**: local HTTP fake servers for third parties, in-memory stores, shared with the app's fake mode |
| Data | real Postgres in e2e, inconsistent setup | functional tests require `DATABASE_URL`, run migrations, boot the real server, clean up by their own IDs |
| Scale | 6,770 unit + 1,303 e2e | 118 unit + 46 functional + 3 adversarial |
| Traceability | none | files named by ledger ID; README maps each guard to its proving test |

The second column is the target: every test is one a human can read, trace to a requirement, and keep or delete.

## Scope — WILL do

1. `skills/test-plan/SKILL.md` (procedure below) with `templates/TEST_PLAN.md` and `templates/SUITE_REVIEW.md`.
2. `scripts/test-inventory.sh`: the runner's JSON before and after → tests added, removed, renamed (Jest/Vitest `--json`, `go test -json`, nextest, `pytest --json-report`, `forge test --json`; anything else skips with a reason).
3. Gate checks 11–13 (below), each with passing and failing fixtures under `tests/fixtures/testplan/`.
4. The AGENTS.md template gains a **Tests** block: levels and commands, test roots, budget, where fakes live, language exceptions, and which kit defaults the repo overrides.
5. `sprint-contract`: "Tests first" points to the test plan. `harness-review` §0: test inventory vs approved plan. README: the skill and checks.
6. ERD-KIT-027 CON-2 records the budget exception (already amended there).

## Scope — will NOT do

- Move any existing test in any repo (each repo migrates in its own contract; pandapay-be after v2.7).
- Choose frameworks, set coverage targets, mutation testing.
- The changed-test register and proof tests themselves: slice 3. This slice only makes the plan **ready** for proof tests (resolution 4).

## The skill, in short

### Layout: the repo's, unless stated otherwise (resolution 1)

Check 11 reads the test roots from the repo's AGENTS.md **Tests** block, written at ONBOARD from what the repo already does. The kit's layout below is the **default for a repo that declares none**, and for repos where David has said to use it (pandapay-be: "tests in a separate folder; keep the parent test dir").

```
test/
  unit/          mirrors src/
  integration/   by area or ledger ID
  e2e/           one file per ledger ID
  live/          opt-in, real third parties, never in CI by default
  support/       shared test-only fakes, fixtures, app bootstrap helpers
```

One runner command per level; integration and e2e run serially. File suffixes stay whatever the repo uses; the folder decides the level. Language exceptions: Go keeps `_test.go` in the package (black-box `package x_test`); Rust keeps unit tests in-module only for private functions; Foundry already uses `test/`.

### Levels and stand-ins

| Level | Boundary | Real | Fake | Never |
|---|---|---|---|---|
| unit | one module or function | the code under test | collaborators, via **fakes** or stubs typed to the collaborator's interface; fixed clock and IDs | database, network, file system |
| integration | our code + **real data source**, no public entry point | data source with migrations applied | third parties | HTTP into our app |
| e2e | the booted app through its public entry point | app, **real data source** | third parties, as **local fake servers** at the network edge | calls to real third parties |
| live | a real third party, opt-in | everything | nothing | running by default or in CI |

**Fakes before mocks.** A fake is a small working implementation (an in-memory store; a local HTTP server that speaks the third party's API and lets a test script its replies). A fake the app's demo mode also uses lives beside the adapter in `src/`; a test-only fake lives in `test/support/fakes/` (or the repo's declared support root). A typed stub is fine in a unit test when the interaction itself is the behaviour. A stub copied into a second file should become a shared fake.

**Real data source where necessary.** Anything SQL decides (constraints, unique indexes, locks, migrations, transactions) is tested against the real database at integration or e2e level. Tests own their rows; a missing `DATABASE_URL` fails loudly.

**Lowest level that can fail for the real reason**, and one rule isn't tested at three levels.

### Test plan first

Before RED, fill `TEST_PLAN.md`, one row per case:

| ID | Level | Behaviour (the test's name) | Traces to | Kind | Stand-ins | Why this level |
|---|---|---|---|---|---|---|
| T1 | e2e | refuses a partner key without the scope with 403 FORBIDDEN_SCOPE | AC-2 | behaviour | none (real Postgres, real guard) | the guard only exists in the booted app |
| T2 | e2e | a broadcast to a deny-listed address is refused before it reaches the broadcaster | F-1, AC-4 | **proof** | fake broadcaster | the exploit is end to end |

- **Behaviour** is one sentence a product person can read; it becomes the test name verbatim.
- **Traces to** an AC ID from the contract's `criteria` block (slice 1b) or a finding ID. A case that traces to nothing is not written.
- **Kind** (resolution 4): `behaviour` or `proof`. A **proof** case demonstrates a finding's exploit, and slice 3's `prove-fix.sh` runs it at base (must fail on an assertion) and head (must pass). Proof cases are planned like any other, and counted separately so a fix's proof never squeezes out behaviour coverage.
- A parameterised table counts as one case when every row checks the same rule (at most 8 rows, each named).
- e2e and integration files are named by ledger ID.

### Budget: David's stated exception to CON-2 (resolution 2)

The kit ships no thresholds (CON-2) **except this one**, because David asked for "not too many test cases that a human cannot review or follow up". ONBOARD writes these numbers into each repo's AGENTS.md **Tests** block, where the repo may change them; the gate reads them from there, and falls back to these defaults only when none are declared.

| | Default |
|---|---|
| New behaviour cases per contract | ≤ 12 |
| Per AC | 1 normal path + ≤ 2 failure or edge cases |
| e2e per contract | ≤ 5 |
| integration per contract | ≤ 4 |
| Proof cases | one per fixed finding, not counted in the 12 |

Over budget: split the contract, or the human approves an `Exception:` line in the plan, which is recorded as a contract amendment. Deleting a duplicate test is always welcome.

### Writing and proving

- No fixed sleeps: wait for the condition, with a cap.
- No real clock or randomness in unit tests; inject `NOW` and ID generators.
- Passing runs print no logs.
- For each security or money guard in the plan, break the guard once, record that its case fails, restore it.
- After GREEN, `test-inventory.sh` prints the added, removed and renamed tests; added names must match the plan.

## Gate checks

| # | Check | Overridable? (CON-12/13) | How |
|---|---|---|---|
| 11 | Added or changed test files sit under the declared test roots (AGENTS.md **Tests** block), else the kit default `test/<level>/` | **Layout yes** (the repo declares its roots) | Match changed paths against test-file patterns (`*.spec.ts`, `*.test.ts`, `*.e2e-spec.ts`, `test_*.py`, `*_test.go`, Rust `tests/*.rs`, `*.t.sol`); declared language exceptions honoured |
| 12 | Every added case is in the plan; counts within the declared budget | **Numbers yes; the plan itself no** (traceability is a proof control) | Count added `it(`/`test(`, `def test_`, `func Test`, `#[test]`, `function test`; each name must appear in the contract's TEST_PLAN; behaviour count ≤ budget unless an approved `Exception:`; proof cases counted separately. **Runs in CI** (committed contracts, slice 1a) |
| 13a | No focused tests (`.only`, `fit(`, `fdescribe(`); a new `.skip` / `#[ignore]` / `t.Skip` carries a ledger ID | **No** (CON-13: a focused or silently skipped test fakes a green run) | Added lines only |
| 13b | No module-path mocking in new tests (`jest.mock('../x')`, `vi.mock('./y')`) | **Yes** (resolution 3: a coding default; the repo can turn it off in its **Tests** block, or the plan can allow one case) | Added lines only |

A contract with no TEST_PLAN (pre-v2.7, or a profile with no tests) skips 11–12 **with the reason printed** (CON-5).

## Branch

**Proposed:** `feat/kit-027-s2-test-plan`, from `master` after slice 1b merges. Not created until David confirms.

## Decisions

| # | Decision | Status |
|---|---|---|
| D1 | Skill name `test-plan` | Locked (v0.2) |
| D2 | Layout: the repo's declared roots win; kit default `test/{unit,integration,e2e,live,support}` otherwise | **Changed in v0.3** (resolution 1) |
| D3 | Language exceptions as above, declared per repo | Locked |
| D4 | Fakes first; typed stubs only in unit tests; real data source where SQL decides; third parties as local fake servers in e2e | Locked |
| D4a | Module-path mocking banned **by default**, overridable | **Changed in v0.3** (resolution 3) |
| D5 | Fakes beside the adapter when the app's fake mode uses them, else the test support root | Locked |
| D6 | Budget numbers as above: David's exception to CON-2, written into each repo's AGENTS.md at ONBOARD | **Changed in v0.3** (resolution 2) |
| D7 | Over budget → split, or an approved `Exception:` recorded as an amendment | Locked |
| D8 | Existing tests never moved by the kit | Locked |
| D9 | Inventory over the runner's JSON | Locked |
| D10 | Plan rows have a **Kind** (`behaviour` / `proof`); proof cases are counted separately | **New in v0.3** (resolution 4) |

## Tests first

### BASELINE
`bash tests/run.sh` at `20afcb0` (slice 1b merge): **51/51**. Recorded before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T09:17:07Z: `bash tests/run.sh testplan`, exit 1, **0/22 passed**, against the unchanged `20afcb0` gate. Each fixture failed on its expectation, not on setup (no SETUP-ERROR):
- `l2`, `p1`, `p2`, `p4`, `p6`, `p9`, `f1`, `f2`, `f4`, `m1`: expected `exit=1` and a `FAIL  …` line; the gate exited 0 (checks 11–13 don't exist).
- `l1`, `l3`, `p3`, `p5`, `p7`, `p8`, `f3`, `m2`, `legacy-contract-skips`: missing the expected `PASS`/`SKIP` line for checks 11–13.
- `i1`–`i3`: exit 2, `scripts/test-inventory.sh` missing.
- Added after implementation, each run against the `20afcb0` gate (copied to `/tmp/g0`) first, and failing there: `p10-exception-unapproved` (exit 0, expected 1) and `m2`'s override-note assertion (09:24Z); `p11-similar-heading-not-plan` (09:31Z, found by the strict gate on this contract: `### Test plan first` was read as the plan). `i1` gained a REMOVED case (AC-7 names removed tests). `i4-symlinked-cwd` (2026-12-19T09:40Z): on David's Mac `i1` failed in `publish-s2.sh` (74/75) because macOS reaches the temp dir through a link (`/var` → `/private/var`); `i4` reproduced it on Linux (0/1) before the fix.

### GREEN
`bash tests/run.sh`: **76/76** (51 unchanged + 25 new); also 76/76 with `TMPDIR` behind a symlink, as on macOS, under `sh` (dash), `dash` and `bash --posix`; `tests/selftest` exits 1. Evidence: `docs/harness/evidence/KIT-TEST-001.md`.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

## Impact map

| Path | Change | Status |
|---|---|---|
| `skills/test-plan/SKILL.md` | new skill | new |
| `skills/test-plan/templates/TEST_PLAN.md` | plan table with Kind | new |
| `skills/test-plan/templates/SUITE_REVIEW.md` | periodic suite review | new |
| `scripts/test-inventory.sh` | added / removed / renamed | new |
| `scripts/verify-harness.sh` | checks 11, 12, 13a, 13b | [GROUNDED] |
| `tests/fixtures/testplan/**` | fixtures for 11–13 and the inventory | new |
| `skills/harness-onboard/templates/AGENTS.md` | Tests block (roots, budget, overrides) | [GROUNDED] |
| `skills/sprint-contract/SKILL.md` | Tests first → test plan | [GROUNDED] |
| `skills/sprint-contract/templates/SPRINT_CONTRACT.md` | TEST_PLAN reference | [GROUNDED] |
| `skills/harness-review/templates/REVIEW.md` | §0 inventory vs plan | [GROUNDED] |
| `README.md` | skill and checks | [GROUNDED] |
| `FEATURES.json` | status of KIT-TEST-001 | [GROUNDED] |
| `docs/harness/contracts/KIT-TEST-001.md` | this contract | new |
| `docs/harness/evidence/KIT-TEST-001.md` | evidence | new |
| `scripts/harness_tests.py` | checks 11–13 and the inventory (amendment 2) | new |
| `tests/lib.sh` | `tp_repo`, `tp_row`, `spec` fixture helpers (amendment 2) | [GROUNDED] |
| `tests/run.sh` | `cmd` fixtures, for scripts other than the gate (amendment 2) | [GROUNDED] |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#2 | traces: AC-10, R-6, R-7 | observable: skills/test-plan/SKILL.md and both templates exist; gate checks 4/5 pass on them
AC-2 | slice: ERD-KIT-027#2 | traces: AC-10, AC-20, CON-12, R-4, R-6 | observable: fixture with no declared roots: new src/foo.spec.ts fails check 11, test/unit/foo.spec.ts passes; fixture whose AGENTS.md declares colocated specs: src/foo.spec.ts passes and the override is printed
AC-3 | slice: ERD-KIT-027#2 | traces: AC-10, CON-2, R-6 | observable: 13 behaviour cases against a 12-case plan fail check 12; with an approved Exception line they pass; a case missing from the plan fails; a budget declared in AGENTS.md replaces the default
AC-4 | slice: ERD-KIT-027#2 | traces: AC-10, R-1, R-6 | observable: a plan with 12 behaviour + 2 proof cases passes check 12; a proof case missing from the plan fails
AC-5 | slice: ERD-KIT-027#2 | traces: AC-20, CON-13, R-1 | observable: added it.only( fails 13a; it.skip( without an ID fails, with PAY-005 passes; an AGENTS.md line trying to allow .only is refused with "non-overridable: focused tests (CON-13)"
AC-6 | slice: ERD-KIT-027#2 | traces: AC-20, CON-12, R-4, R-7 | observable: jest.mock('../payments/x') fails 13b by default; passes when the repo's Tests block turns 13b off; the override is printed
AC-7 | slice: ERD-KIT-027#2 | traces: AC-10, R-6 | observable: test-inventory.sh on a before/after Jest JSON pair prints added, removed and renamed tests; an unsupported runner prints SKIP with a reason
AC-8 | slice: ERD-KIT-027#2 | traces: CON-5 | observable: a contract with no TEST_PLAN skips checks 11-12 with a printed reason; the v26-legacy-layout fixture still passes
AC-9 | slice: ERD-KIT-027#2 | traces: CON-6 | observable: bash tests/run.sh green; ./scripts/verify-harness.sh --strict green on the branch
```

## Blocking questions

None. Branch `feat/kit-027-s2-test-plan` confirmed by David, 2026-12-19 ("Yes, proceed").

## FEATURES.json entry

`KIT-TEST-001`, verify `bash tests/run.sh testplan`, FAIL → PENDING_REVIEW by the executor when green. PASS is David's.

## Effect on pandapay-be (after v2.7; recorded, not done here)

pandapay-be TEST-001 slice B ("shared doubles") becomes **shared fakes**: a recording `WhatsappSender`, an in-memory conversation state, local Paystack and Meta fake HTTP servers for e2e. Its ONBOARD declares the `test/` layout (David's instruction) and migrates specs from `src/` in its own contract, so files are cleaned once, in their final place.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 2. Impact map adds `scripts/harness_tests.py` (checks 11–13 in Python, like `harness_trace.py`, to keep Markdown and diff parsing out of shell: F7), `tests/lib.sh` (fixture helpers) and `tests/run.sh` (a fixture may run a `cmd` instead of the gate, for the inventory). Scope additions inside existing items: the inventory also reads `go test -json` and pytest `--json-report` (contract named Jest only; nextest/forge are **not** implemented and print SKIP); a test that disappears and one that appears in the same file count as a rename; Go `_test.go` and Rust `tests/*.rs` are exempt from check 11 because the language places them; a skip needs the ledger ID on the same line; an `Exception:` line counts only with an Amendments row containing "exception"; this contract declares `Test plan: N/A` (its tests are gate fixtures); the plan heading must be exactly `## Test plan` | Needed to implement and test the approved checks; found while writing the RED fixtures | executor, recorded for review |
| 2026-12-19 | 1. Criteria traces corrected before EXECUTE: AC-4 cited `D10`, which check 14 resolves to the **ERD's** D10 (ERD required), not this contract's D10 (proof cases); now traces R-1, R-6. All criteria now trace David's test instructions R-6 (separate folder, reviewable count) and R-7 (fakes, real data source) where they apply | Recheck against master: check 14 passed while the meaning was wrong (review finding R2 of slice 1b, in practice) | executor, recorded for review |
| 2026-12-18 | v0.3: v2.7 contract format (ERD citation, CON inheritance, criteria block, branch); runs after slice 1b; layout from the repo (D2); budget as David's recorded exception to CON-2 (D6); module-path mocking an overridable default (D4a, check 13b); proof cases in the plan (D10); check 12 runs in CI | ERD-KIT-027 precedence rules (CON-12/13) and committed state (D1) | David, 2026-12-18 (order: "it should run after slice 1b") |
