# EVIDENCE — KIT-TEST-001

Branch `feat/kit-027-s2-test-plan` from `master` at `20afcb0` (slice 1b merge). Uncommitted until David publishes; gate runs used a scratch commit in a throwaway copy (check 7 compares commits).

## Criteria

| AC | Command / check | Exit | Key result | Base | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | read `skills/test-plan/SKILL.md`, `templates/TEST_PLAN.md`, `templates/SUITE_REVIEW.md`; gate checks 4/5 | 0 | `PASS  skills: frontmatter valid (retrievable)` | 20afcb0 | 2026-12-19 | Pass | |
| AC-2 | fixtures `l1-default-root-pass`, `l2-default-src-fails`, `l3-repo-colocated-pass` | 0 · 1 · 0 | `FAIL  test layout: outside the declared test roots: src/key.spec.ts`; with `roots: src` it passes and prints `tests: AGENTS.md overrides the kit default for: roots` | 20afcb0 | 2026-12-19 | Pass | RED first |
| AC-3 | `p1-not-in-plan`, `p2-over-budget`, `p3-exception-approved`, `p10-exception-unapproved`, `p4-agents-budget`, `p9-e2e-budget` | 1 · 1 · 0 · 1 · 1 · 1 | "not in the plan: something unplanned"; "13 behaviour cases, budget 12"; passes with `Exception:` + Amendments row; fails with the line alone; AGENTS budget 2 replaces 12; 6 e2e vs 5 | 20afcb0 | 2026-12-19 | Pass | RED first |
| AC-4 | `p5-proof-counted-separately`, `p6-proof-missing-from-plan` | 0 · 1 | `PASS  test plan (12 behaviour + 2 proof, budget 12)`; "not in the plan: unplanned proof" | 20afcb0 | 2026-12-19 | Pass | RED first |
| AC-5 | `f1-only-fails`, `f2-skip-without-id`, `f3-skip-with-id`, `f4-agents-cannot-allow-only` | 1 · 1 · 0 · 1 | focused test added; skip without a ledger ID; `PAY-005` on the line passes; `focused: allowed` refused with "non-overridable: focused tests (CON-13)" | 20afcb0 | 2026-12-19 | Pass | RED first |
| AC-6 | `m1-module-mock-fails`, `m2-module-mock-allowed` | 1 · 0 | "module-path mocking: jest.mock('../payments/x') in test/unit/key.spec.ts"; `mocking.module-path: allowed` passes and prints the override | 20afcb0 | 2026-12-19 | Pass | RED first |
| AC-7 | `i1-jest-inventory`, `i2-go-inventory`, `i3-unsupported-skips`, `i4-symlinked-cwd` | 0 · 0 · 0 · 0 | RENAMED a -> b, ADDED y, REMOVED old one/old two, "1 added, 2 removed, 1 renamed"; go `ADDED  p: TestB`; unknown JSON prints `SKIP  test-inventory: unrecognised runner output (…)` | 20afcb0 | 2026-12-19 | Pass | pytest parser untested by fixture (see R3) |
| AC-8 | `p7-no-plan-skips`, `p8-plan-na`, `legacy-contract-skips`; `v26-legacy-layout` | 0 each | `SKIP  test plan (contract has no Test plan)`; N/A passes with its reason; pre-2.7 skips; v2.6 fixture unchanged | 20afcb0 | 2026-12-19 | Pass | CON-5 |
| AC-9 | `bash tests/run.sh` under `sh`, `dash`, `bash --posix`; self-test; `verify-harness.sh --strict --base origin/master` on a scratch commit | 0 · 0 · 0 · 1 · 0 | 76/76 each shell, and with a symlinked `TMPDIR`; self-test exits 1; `harness verify: green (0 skipped)` | 20afcb0 | 2026-12-19T09:33Z | Pass (local) | **macOS CI job (bash 3.2.57) confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** at `20afcb0`: 51/51.
- **RED** 2026-12-19T09:17:07Z, the 22 first fixtures against the unchanged `20afcb0` gate: 0/22, each failing on its expectation, none in setup. Three fixtures added later (`p10`, `p11`, `m2`'s second assertion) and the extended `i1` each failed against a copy of the `20afcb0` gate before passing.
- **GREEN**: 76/76 (51 earlier + 25 new); the 51 unchanged.
- **Mac run 1** (`publish-s2.sh`, bash 3.2.57, 2026-12-19 10:34 WAT): 74/75, `i1` missing its three per-file lines. Cause: `/var` → `/private/var`, so Jest's absolute paths and `getcwd()` disagreed and paths weren't made relative (counts still matched). Fix: resolve links on both sides. RED `i4` 0/1 on Linux, then 1/1.

## Other checks

- `shellcheck -x scripts/*.sh tests/run.sh` and `shellcheck -s bash tests/lib.sh`: clean. (`tests/lib.sh` has no shebang because it is sourced; plain `shellcheck tests/lib.sh` gives SC2148 on master too.)
- `scripts/*.py` parse with `ast`; `harness_tests.py` sets `sys.dont_write_bytecode` so the gate leaves no `__pycache__` in a consumer repo (F9 again: the first run left one, containment would have caught it).
- Dogfood: this contract runs checks 11–13 on itself; its plan is `Test plan: N/A` (gate fixtures). The strict run first reported "2 behaviour + 0 proof": the parser took `### Test plan first` for the plan. Fixed (exact heading) and fixture `p11` added.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F11 | Medium | Inventory paths not made relative when the working dir is reached through a symlink (every macOS temp dir); found only on the Mac | fixed here (i4); shows why the macOS run matters |
| F10 | Medium | Plan heading matched by prefix; a section titled "Test plan first" was read as the plan | fixed here (p11) |
| F1, F4, F6 | High/Med | Pre-existing gate bugs | still open: own contracts before slice 3. F1 matters here too: check 8 still accepts this contract's RED by wording |

## Decisions taken in EXECUTE

Amendments 1–2 in the contract.
