# SPRINT CONTRACT — KIT-GATES-003: RED must be a real run; one default branch, found one way

**Status:** APPROVED 2026-12-19 (David: "proceed", with D1 and D2 as proposed; branch confirmed). **Kit:** `master` at `99bd37f` (v2.6 + slices 1a, 1b, 1c, 2).

## Work-type profile (required)

- [x] `hotfix`: three gate bugs found in slice 1a's review (F1, F4, F6), fixed before slice 3 builds on check 8. Hotfix contracts may cite `slice: none` (D10).

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh gates` (and all). Must pass on Linux `sh` (dash) **and** macOS `sh` (bash 3.2) (F7, F11).

## Design source

- **ERD slice implemented:** none (hotfix). The bugs undermine ERD-KIT-027 **AC-1** (RED is proof the test can fail) and the branch rule every slice relies on.
- **Rules actively satisfied:** **CON-4** (no new tools), **CON-5** (v2.6 contracts keep today's check 8: D1), **CON-6** (fixtures for every path), **CON-13** (proof is not overridable).

## Problem

Reproduced on `99bd37f`, 2026-12-19:

| F | Severity | Bug | Reproduction |
|---|---|---|---|
| F1 | High | Check 8 passes any RED section containing "assert", "expect" or "to be". A prediction passes: the KIT-WORKFLOW-003A1c draft's "Each must fail on its expectation" did. So does the **unfilled template** (`<non-zero>`, `<the assertion message …>`) | `grep -A6 'RED (recorded before EXECUTE)' skills/sprint-contract/templates/SPRINT_CONTRACT.md` matches "assertion" |
| F4 | Medium | With no `origin/HEAD` (common in fresh clones and CI), `git rev-parse --abbrev-ref origin/HEAD` prints `origin/HEAD` **and** fails, so `… \|\| echo origin/master` yields a two-line base: `origin/HEAD⏎origin/master`. Checks 7, 1b, 16 get a base that isn't a ref | scratch clone with `git remote set-head origin -d`: base printed as two lines |
| F6 | High | Same lookup in check 9: the pipeline's status is `sed`'s, so the default branch becomes `HEAD`. Uncommitted work **on `master`** then passes as "on a feature branch (master)" | same scratch clone: `def=[HEAD]` |

## Scope — WILL do

1. **One lookup, `default_ref()`**, used by checks 1b, 7, 9, 16: `git symbolic-ref -q --short refs/remotes/origin/HEAD`; else the first of `origin/main`, `origin/master` that resolves; else nothing. Always one line or empty.
2. **Base:** `--base` if given, else `default_ref()`. If neither resolves, checks that need a base **skip with the reason** ("no base: pass --base, or run `git remote set-head origin -a`") instead of running on a bad one.
3. **Check 9:** the default branch is `default_ref()` without `origin/`. If unknown, `main` and `master` are both treated as default (so dirty work there fails) and the line says the default was guessed.
4. **Check 8, v2.7 contracts** (a `criteria` block): the RED section (from its heading to the next heading) must have
   - an ISO-8601 date-time (`2026-12-19T10:05:13Z`),
   - a non-zero exit (`exit 1`, `exit=1`, `Exit code:` `` `1` ``),
   - no unfilled template placeholder (`<…>`),
   and no "N/A" unless the profile changes no behaviour (`ops-docs`, `code-audit`, `product-erd`), as the template already says. Each failure names what's missing.
5. **Check 8, v2.6 contracts:** unchanged (D1).
6. **Template:** the RED block in `SPRINT_CONTRACT.md` says what check 8 now requires.
7. **Dogfood:** the kit's own active contract passes the new check 8.

## Scope — will NOT do (this sprint)

- Proving RED happened **before** the implementation, or at base: slice 3 (proof fails at base, passes at head).
- Checking that RED's command is the contract's test command.
- Verifying `mergeSha` is a real merge commit (1c review R3): candidate for slice 3.
- Any consumer change (CON-10).

## Target

- **Repo:** `David405/harness-kit`.

## Branch (feature branch — mandatory)

**Proposed:** `fix/kit-gate-f1-f4-f6`, from `master` at `99bd37f`. Confirmed by David, 2026-12-19.

## Decisions (D1–D2 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | Which contracts get the stricter check 8 | **v2.7 only** (CON-5). v2.6 contracts, including pandapay-be's, keep today's check until ONBOARD moves them | Also v2.6, at least rejecting unfilled `<…>` placeholders: catches more, but may turn existing consumer contracts red on upgrade | Locked (David, 2026-12-19) |
| D2 | Unknown default branch in check 9 | Treat `main` and `master` as default and say it guessed | Skip check 9 with the reason (safer to read, but then dirty `master` silently isn't checked) | Locked (David, 2026-12-19) |

## Tests first

### BASELINE
2026-12-19T11:57:17Z: `bash tests/run.sh` at `99bd37f`: **112/112**, before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T11:58:01Z: `bash tests/run.sh gates` against the unchanged `99bd37f` gate, exit 1, **3/15 passed**, no SETUP-ERROR. The 12 failures are each the expected line missing (and, for the fail cases, exit 0 where 1 was expected): every check-8 case, the single-line base, the no-base skip, dirty `main` with no `origin/HEAD`. The 3 passes are guards that are already true: `red08-v26-unchanged`, `branch03-feature-no-origin-head`, `branch04-origin-head-wins`.

### GREEN
2026-12-19T12:05Z: `bash tests/run.sh` **125/125** (112 earlier − 2 retired known-weak + 15 new), under `sh`, `dash`, `bash --posix` and a symlinked `TMPDIR`. Evidence: `docs/harness/evidence/KIT-GATES-003.md`.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures planned (CON-6): `red-real-run` (pass), `red-prediction` (fail), `red-template-unfilled` (fail), `red-no-time` (fail), `red-exit-zero` (fail), `red-na-ops-docs` (pass), `red-na-hotfix` (fail), `red-v26-unchanged` (pass, old wording); `base-no-origin-head` (single-line base, check 7 runs), `base-unresolvable-skips`; `branch-dirty-master-no-origin-head` (fail), `branch-feature-no-origin-head` (pass), `branch-origin-head-set` (pass, uses it).

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/verify-harness.sh` | `default_ref()`; base and check 9 use it; check 8 calls the helper for v2.7 | [GROUNDED] |
| `scripts/harness_evidence.py` | `red <contract>`: check 8 for v2.7 contracts | [GROUNDED] |
| `tests/fixtures/gates/**` | fixtures | new |
| `tests/lib.sh` | `set_red`, `set_profile`, `g_repo`, `g_commit`; `contract27`'s RED gains a date-time (amendment 1) | [GROUNDED] |
| `tests/fixtures/characterization/known-weak/**` | f4, f6 retired: bugs fixed (amendment 2) | [GROUNDED] |
| `skills/sprint-contract/templates/SPRINT_CONTRACT.md` | RED block states the rule | [GROUNDED] |
| `FEATURES.json` | KIT-GATES-003 entry | [GROUNDED] |
| `docs/harness/contracts/KIT-GATES-003.md` | this contract | new |
| `docs/harness/evidence/KIT-GATES-003.md` | evidence | new |
| `docs/harness/reviews/KIT-GATES-003.md` | self-review | new |

## Success criteria

```criteria
AC-1 | slice: none | traces: F1, AC-1 | observable: a v2.7 contract whose RED is a prediction, the unfilled template, has no date-time, or exits 0 fails check 8 with a line naming what is missing; a real run (date-time, non-zero exit, no placeholders) passes
AC-2 | slice: none | traces: F1, CON-5 | observable: N/A passes only under ops-docs, code-audit or product-erd profiles; a v2.6 contract with today's wording still passes check 8
AC-3 | slice: none | traces: F4 | observable: with no origin/HEAD the gate uses a single-line base (origin/main or origin/master) and check 7 runs; with no resolvable base, checks needing one skip with the reason
AC-4 | slice: none | traces: F6 | observable: with no origin/HEAD, uncommitted work on master fails check 9; a feature branch passes; with origin/HEAD set, its branch is the default
AC-5 | slice: none | traces: CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos job; ./scripts/verify-harness.sh --strict --base origin/master --run-verify green on the branch, including the new check 8 on this contract
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (fixture and gate results)
- [x] BASELINE before the gate edit; RED before EXECUTE
- [x] Portability: macOS `sh` (F7, F11)

## Edge cases / failure modes

- A RED recorded as several runs (fixtures added later): one date-time and one non-zero exit in the section is enough; later runs may be listed too.
- A RED whose tool reports failure counts but no exit code: must also state the exit; `tests/run.sh` and every test runner have one.
- `origin/HEAD` pointing at a branch that was deleted: `symbolic-ref` returns it but it won't resolve, so the fallback runs.
- Local-only repo (no remote): no base; base checks skip with the reason; check 9 guesses `main`/`master`.

## Threat model

The new check 8 can still be fooled by a made-up run: an agent can write a date-time and "exit 1" without running anything. What it removes is the cheap failure mode, a prediction or an unfilled template passing as proof. Real proof that the test fails at base is slice 3.

## Blocking questions (gates)

None. Approved with D1, D2 and the branch, 2026-12-19.

## FEATURES.json entry

`KIT-GATES-003`, priority 4 (before slice 3), verify `bash tests/run.sh gates`, FAIL → PENDING_REVIEW by the executor when green. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. `contract27` (the shared v2.7 fixture contract in `tests/lib.sh`) records RED with a date-time | Its RED had none, so every v2.7 fixture would fail the new check 8 | executor, recorded for review |
| 2026-12-19 | 2. `characterization/known-weak/f4-no-origin-head-skips-containment` and `f6-no-origin-dirty-main-passes` deleted. Their scenarios (no remote; dirty `main` with no remote) are now `gates/base02-no-base-skips` and `gates/branch02-dirty-main-guessed`, with the fixed expectations. `known-weak/f1` stays: it uses a v2.6 contract, which D1 leaves unchanged | They pinned the bugs this contract fixes, so they failed once fixed; same as slice 1a's amendment 2 (f5) | executor, recorded for review |
