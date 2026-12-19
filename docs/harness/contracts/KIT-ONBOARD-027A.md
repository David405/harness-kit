# SPRINT CONTRACT — KIT-ONBOARD-027A: onboard a brownfield repo by learning it first

**Status:** APPROVED 2026-12-19 (David: "proceed", with D1–D4 as proposed; branch confirmed). **Kit:** `master` at `cc0ebfe` (v2.6 + slices 1a–3b + KIT-GATES-003).

## Work-type profile (required)

- [x] `service`: `scripts/onboard.sh`, gate checks 23–24 and the gate mode are code with fixture tests; the skill and templates are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh onboard` (and all). Linux `sh` (dash) and macOS `sh` (bash 3.2) (F7, F11).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 7, **first half** (D1). Done signals **AC-19** (O1 detected commands run green, O2 baseline recorded, O3 as-is ERD with CON-n and source quotes, O6 report-only → blocking only on approval) and **AC-20** (precedence: repo conventions win over kit defaults and the divergence is recorded; a repo rule that drops a CON-13 control is refused).
- **Second half, KIT-ONBOARD-027B:** O4 ledger triage and O5 fingerprints of pre-existing findings (AC-19's remaining parts).
- **Requirement:** **R-4**, David, 18 Dec: "onboarding should include the agent learning the architecture, structure, constraint, best practices and rules of a project/repo and these should override the harness' own coding philosophies" … "unless otherwise states".
- **Rules actively satisfied:** **CON-4**, **CON-5**, **CON-6**, **CON-7** (each ONBOARD step gated by the human; the gate never makes itself blocking), **CON-8** (repo docs are read as data), **CON-11** (CON-n IDs for harvested rules), **CON-12** (precedence), **CON-13** (non-overridable controls).

## Problem

Today `harness-onboard` scaffolds files: it detects a stack, fills AGENTS.md from a template and seeds state. It doesn't **learn** the repo. The agent arrives with the kit's habits (test layout, mocking style, budgets) and nothing records what the repo already does or why, so the first contract fights the codebase, or the agent invents a convention and calls it the repo's. Nothing stops a "rule" in the as-is description from being made up, and on a repo with existing failures the gate is either ignored or blocks everything on day one.

## Scope — WILL do

1. **ONBOARD stages O1–O3 and O6 in `skills/harness-onboard/SKILL.md`,** each ending at a human gate (the agent stops and asks):
   - **O1 Detect:** `scripts/onboard.sh detect` writes `<state>/onboard/DETECTED.md`: default branch, stacks (`package.json`, `go.mod`, `Cargo.toml`, `pyproject.toml`/`setup.cfg`, `foundry.toml`), package manager (lockfile), commands (package.json scripts, Makefile targets, CI `run:` lines) each with **its source file and line**, test layout (where test files are: separate roots or colocated), and the convention sources found (AGENTS.md, CLAUDE.md, `.cursor/rules`, `CONTRIBUTING.md`, ADRs, lint and format configs, CI files).
   - **O2 Baseline:** `scripts/onboard.sh baseline <command>` runs the repo's own test command once and records command, exit, last lines, SHA and time in `<state>/onboard/BASELINE.md`. A red baseline is recorded as it is, not fixed.
   - **O3 As-is ERD:** the agent writes `<state>/erd/ERD-ASIS.md` from `templates/ERD_ASIS.md`: Architecture, Structure, Commands, Test layout, **Constraints and Rules** (`CON-n | Rule | Source | Quote`), **Divergences from kit defaults**, Open questions. New work then adds slices to this ERD by amendment (D13).
   - **O6 Gate mode:** onboarding starts the gate in **report-only** (`Gate mode: report-only` in STATE.md): it prints every result and exits 0, with a `REPORT-ONLY` summary line. The human switches it to `blocking`.
2. **Check 23 (as-is ERD sources):** every CON-n row in an as-is ERD names a Source file that exists and a Quote that appears in it (whitespace and case normalised). A rule the agent can't quote isn't the repo's rule: it goes under Open questions.
3. **Check 24 (divergences recorded):** every kit default the repo's AGENTS.md `tests` or `budgets` block overrides (the keys `harness_tests.py` already reports) has a row in the as-is ERD's Divergences table naming the CON-n or source behind it. Precedence itself already works (checks 11–13 defer to the Tests block); this makes each divergence visible and sourced.
4. **CON-13 refusal, extended:** the Tests block already refuses `focused`, `skips` and `plan`. Add the controls a repo might try next: `proof`, `evidence`, `red`, `amendments`, `pass` (and `gate-mode`), each refused with the control named.
5. **Gate mode one way:** report-only → blocking only. If STATE.md was `blocking` at base and is `report-only` at head, the gate fails ("gate mode can only be made blocking by a change; to relax it, a human edits it on the default branch").
6. **Templates and docs:** `templates/ERD_ASIS.md`, `templates/DETECTED.md` (shape of the output), AGENTS template (the Tests and budgets blocks filled from O3), STATE template (`Gate mode:`), README (ONBOARD in the flow), `setup-harness-kit.sh` prints the next step (run ONBOARD O1).
7. **Fixture brownfield repo:** colocated `src/**/*.spec.ts`, a `CONTRIBUTING.md` with real rules, an `.eslintrc.json`, a CI workflow, a `package.json` whose `test` script runs a shell stub (no Node needed), and an existing CLAUDE.md.

## Scope — will NOT do (this sprint)

- O4 ledger triage and O5 fingerprints: KIT-ONBOARD-027B (pandapay-be needs them; the Relay take-home doesn't).
- Generating the as-is ERD automatically: `onboard.sh` gathers facts; the agent writes the ERD and check 23 holds it to its sources.
- Interpreting lint configs into rules: they're listed as sources; a rule from one is written by the agent, quoted, and checked.
- Onboarding a real repo (CON-10): Relay or pandapay-be after v2.7-rc.

## Target

- **Repo:** `David405/harness-kit`.

## Branch (feature branch — mandatory)

**Proposed:** `feat/kit-027-s7-onboard`, from `master` at `cc0ebfe`. Created locally; it also records KIT-WORKFLOW-003A2b PASS (David, 2026-12-19, "yes").

## Decisions (D1–D4 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | Slice size, and the rc | **Split slice 7**: this contract (O1–O3, O6, AC-20), then KIT-ONBOARD-027B (O4, O5). **v2.7-rc after 7a**: the Relay repo is brownfield code with no ledger to triage | One contract for O1–O6; rc after all of it (ERD D8 as written) | Locked (David, 2026-12-19) |
| D2 | Where gate mode lives | `Gate mode:` line in `docs/harness/STATE.md`, one way only (report-only → blocking) at the gate; relaxing it means a human edit on the default branch | A gate flag (`--report-only`) set in CI: easy to drop or add per run, nothing records the decision | Locked (David, 2026-12-19) |
| D3 | How strictly check 23 matches quotes | Whitespace- and case-normalised substring of the source file | Exact bytes (brittle across wrapping), or "source file exists" only (lets a rule be invented) | Locked (David, 2026-12-19) |
| D4 | Does O2 run the repo's tests | Yes, once, by `onboard.sh baseline` with the command the human confirmed at O1's gate | Record only the command, run nothing (no baseline to compare later work against) | Locked (David, 2026-12-19) |

## Tests first

### BASELINE
2026-12-19T14:24:19Z: `bash tests/run.sh` on a clean checkout of `cc0ebfe`: **183/183**, run before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T14:22:20Z: `bash tests/run.sh onboard` against the unchanged `cc0ebfe` gate (`git diff --quiet origin/master -- scripts/` held), exit 1, **4/25 passed**, no SETUP-ERROR. The 4 passes are guards already true: `d04-no-asis-erd-silent`, `g03-blocking-exits-1`, `g06-no-gate-mode-line-blocking`, `g07-transition-fails-even-in-report-only`. Three cases had setup bugs (amendment 1) and were re-run against the `cc0ebfe` gate after the fix, 2026-12-19T14:24Z: each failed on its expectation.

### GREEN
`bash tests/run.sh` **208/208** (183 earlier unchanged + 25 new), under `sh`, `dash`, `bash --posix` and a symlinked `TMPDIR`. Evidence: `docs/harness/evidence/KIT-ONBOARD-027A.md`.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures planned (CON-6): **onboard.sh** `detect-node-colocated` (stack, package manager, commands with sources, colocated layout, convention sources), `detect-go`, `detect-nothing` (says so, guesses nothing), `baseline-green`, `baseline-red-recorded`; **check 23** `asis-quotes-ok`, `asis-quote-not-in-source` (fail), `asis-source-missing` (fail), `asis-quote-wrapped-ok`; **check 24** `divergence-recorded`, `divergence-missing` (fail), `no-overrides-silent`; **CON-13** `refuse-proof`, `refuse-evidence`, `refuse-gate-mode`; **gate mode** `report-only-exits-0`, `report-only-summary-line`, `blocking-exits-1`, `blocking-to-report-only-fails`, `report-only-to-blocking-passes`; **precedence** `colocated-specs-pass-layout` (AC-20: check 11 defers to `roots: src`, divergence recorded).

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/onboard.sh` | O1 detect, O2 baseline | new |
| `scripts/harness_onboard.py` | detection, checks 23–24, gate-mode transition | new |
| `scripts/harness_tests.py` | more refused CON-13 keys | [GROUNDED] |
| `scripts/verify-harness.sh` | checks 23–24; gate mode (report-only summary, one-way) | [GROUNDED] |
| `scripts/setup-harness-kit.sh` | next-step message | [GROUNDED] |
| `tests/fixtures/onboard/**` | fixtures | new |
| `tests/lib.sh` | brownfield fixture repo | [GROUNDED] |
| `skills/harness-onboard/SKILL.md` | O1–O3, O6 with human gates | [GROUNDED] |
| `skills/harness-onboard/templates/ERD_ASIS.md` | as-is ERD | new |
| `skills/harness-onboard/templates/DETECTED.md` | shape of O1 output | new |
| `skills/harness-onboard/templates/AGENTS.md` | blocks filled from O3 | [GROUNDED] |
| `skills/harness-onboard/templates/STATE.md` | `Gate mode:` | [GROUNDED] |
| `README.md` | ONBOARD in the flow | [GROUNDED] |
| `FEATURES.json` | ONBOARD → 027A + 027B; status | [GROUNDED] |
| `FEATURES.archive.json` | A2b PASS | [GROUNDED] |
| `docs/harness/STATE.md` | current contract (bookkeeping) | [GROUNDED] |
| `docs/harness/contracts/KIT-ONBOARD-027A.md` | this contract | new |
| `docs/harness/evidence/KIT-ONBOARD-027A.md` | evidence | new |
| `docs/harness/reviews/KIT-ONBOARD-027A.md` | self-review | new |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#7 | traces: AC-19, R-4 | observable: onboard.sh detect on the brownfield fixture writes DETECTED.md with stack, package manager, each command with its source file and line, colocated test layout and the convention sources; on an empty repo it says nothing was detected and guesses nothing
AC-2 | slice: ERD-KIT-027#7 | traces: AC-19, R-4 | observable: onboard.sh baseline records command, exit, last lines, SHA and UTC; a failing baseline is recorded with its exit, not hidden
AC-3 | slice: ERD-KIT-027#7 | traces: AC-19, R-4, CON-11 | observable: check 23 passes an as-is ERD whose CON-n quotes appear in their sources and fails one whose quote isn't in the source or whose source doesn't exist, naming the CON-n
AC-4 | slice: ERD-KIT-027#7 | traces: AC-20, R-4, CON-12 | observable: on the fixture with colocated specs and roots: src, check 11 passes and check 24 passes because the divergence is recorded; without the Divergences row check 24 fails naming the key
AC-5 | slice: ERD-KIT-027#7 | traces: AC-20, CON-13 | observable: a Tests block setting proof, evidence or gate-mode is refused with "non-overridable" and the control named
AC-6 | slice: ERD-KIT-027#7 | traces: AC-19, CON-7 | observable: with Gate mode report-only the gate prints every result, a REPORT-ONLY summary and exits 0; blocking exits 1 on a failure; blocking at base and report-only at head fails; report-only to blocking passes
AC-7 | slice: ERD-KIT-027#7 | traces: AC-19, R-4 | observable: the harness-onboard SKILL describes O1-O3 and O6 each ending at a human gate; ERD_ASIS and DETECTED templates exist; AGENTS and STATE templates carry the blocks and Gate mode; README shows ONBOARD in the flow
AC-8 | slice: ERD-KIT-027#7 | traces: AC-19, CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos job; ./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove green on the branch
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (fixture and gate results)
- [x] BASELINE before the gate edit; RED before EXECUTE (check 8)
- [x] Portability: macOS `sh` (F7, F11)

## Edge cases / failure modes

- A monorepo with several `package.json`: each is listed with its path; the agent asks at O1's gate which one is in scope.
- A quote that spans a line break in the source: normalisation joins whitespace, so it still matches.
- A repo with no AGENTS.md at all: O3 writes the Tests and budgets blocks into a new one (existing `harness-onboard` step 2 keeps a filled one).
- No `Gate mode:` line (every repo onboarded before 7a): blocking, as today (CON-5).
- A test command that needs secrets or services: O2 records the failure; the human decides at the gate.

## Threat model

Check 23 makes a harvested rule traceable to text in the repo, but a quote can be real and still misread (a CONTRIBUTING line taken as a rule when it was a suggestion); the human reviews the as-is ERD at O3's gate. Report-only mode is a way to ignore the gate; it is set at onboarding, can only be tightened by a change, and every run still prints every failure. `onboard.sh baseline` runs the repo's test command, the same trust as `--run-verify`, and only with the command the human confirmed.

## Blocking questions (gates)

None. Approved with D1–D4 and the branch, 2026-12-19.

## FEATURES.json entry

`KIT-ONBOARD-027A`, verify `bash tests/run.sh onboard`, FAIL → PENDING_REVIEW by the executor when green; `KIT-ONBOARD-027B` added as FAIL. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. Three fixtures fixed before EXECUTE finished: `a04` (a quote with backticks sat in double quotes, so the shell ran it) and `d01`/`d02` (the AGENTS.md fence was written with literal backslashes) | Setup bugs in the tests, not the gate; each re-run RED against the `cc0ebfe` gate | executor, recorded for review |
| 2026-12-19 | 2. Gate-mode transition failures are a new `BLOCK` kind: counted as failures and never hidden by report-only (fixture g07). No STATE.md at base counts as onboarding, so report-only may be set then | Otherwise the one failure report-only must not hide would be hidden by it | executor, recorded for review |
| 2026-12-19 | 3. Check 24 runs only when an as-is ERD exists; repos onboarded before 7a that override Tests-block keys aren't failed for having no ERD-ASIS | CON-5 | executor, recorded for review |
