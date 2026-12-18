# EVIDENCE — KIT-WORKFLOW-003A1a

Branch `feat/kit-027-s1a-gate-tests-state` from `0b2c0b7`. Uncommitted (the kit's publish rule: no commit without David's approval). Gate runs below used a scratch commit in a throwaway copy, because check 7 compares commits, not the working tree.

## Criteria

| AC | Command / check | Exit | Key result | Base | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh` (also `GATE_SH="bash --posix"`) · `FIXTURES_DIR=tests/selftest bash tests/run.sh` | 0 · 1 | 36/36 fixtures; self-test caught 2/2 wrong expectations | 0b2c0b7 | 2026-12-18 | Pass | Stable over 3 consecutive runs after the SC2337 fix |
| AC-2 | `GATE=<gate@0b2c0b7> bash tests/run.sh characterization` (BASELINE) | 0 | 30/30: checks 1–10 each have pass + fail fixtures; 6 known-weak behaviours pinned | 0b2c0b7 | 2026-12-18 | Pass | f5 later moved to `c07-containment/pass-glob` by amendment 2 |
| AC-3 | `bash tests/run.sh state` | 0 | docs-harness-default, env-override-wins, both-layouts-warns pass | 0b2c0b7 | 2026-12-18 | Pass | RED first (below) |
| AC-4 | `bash tests/run.sh ci` | 0 | check7-runs-with-committed-state exits 1 on check 7 | 0b2c0b7 | 2026-12-18 | Pass | RED first (below) |
| AC-5 | `state/v26-legacy-layout` on both gates | 0 | Same result at 0b2c0b7 and on the branch | 0b2c0b7 | 2026-12-18 | Pass | CON-5 |
| AC-6 | `grep -rn "Contracts stay\|deliberately NOT tracked\|Contracts are local\|stay local working"` | — | Only `BOOTSTRAP.md` (deprecated, out of scope) | — | 2026-12-18 | Pass | `pr-creation.mdc` and `create-pull-request` left alone: "keep local" there means keep IDs out of the PR body, still true |
| AC-7 | `.github/workflows/harness.yml` parsed | — | Steps: fixtures (+ self-test), gate, not-covered note; `permissions: contents: read` | — | 2026-12-18 | Pass (local) | Needs the PR's CI run to confirm |
| AC-8 | `shellcheck` on all changed scripts; dependency scan | 0 | Clean; no new tools | — | 2026-12-18 | Pass | Runner had a real `pipefail` race (SC2337), fixed |
| AC-9 | `sh scripts/verify-harness.sh --strict --base 0b2c0b7` on the branch (scratch commit) | 0 | **green, 0 skipped**: checks 6, 7, 8 ran on committed state | 0b2c0b7 | 2026-12-18T05:34:13Z | Pass | First run failed check 2 (5 merged kit features never PASSed); David decided PASS, recorded (amendment 6) |

## RED (recorded before the gate edit)

`bash tests/run.sh state; bash tests/run.sh ci` against the unchanged gate, 2026-12-18T05:27:56Z: 5 fixtures failed **on their expectations** (missing `state:` lines; exit 0 where check 6/7 should fail; missing containment PASS for the glob row), none on setup. `v26-legacy-layout` passed, as it should.

## GREEN

All 36 fixtures pass; characterization 30/30 (the same count as BASELINE; one expectation changed deliberately, amendment 2).

## Findings (recorded, not fixed in this slice)

| F | Severity | Behaviour (pinned by fixture) | Status |
|---|---|---|---|
| F1 | High | Check 8 accepts a *predicted* RED: any "expect" within 6 lines passes (`known-weak/f1`) | confirmed |
| F2 | Medium | Check 1 accepts prose as a runnable `verify` (any text with a space) (`known-weak/f2`) | confirmed; slice 1c |
| F3 | Medium | Check 7 matches a changed file anywhere in the contract text, not only the impact map (`known-weak/f3`) | confirmed |
| F4 | Medium | With no `origin/HEAD`, the base becomes "origin/HEAD⏎origin/master", so containment skips (`known-weak/f4`) | confirmed |
| F6 | **High** | Same pattern in check 9: with no `origin/HEAD`, dirty `main` passes as "on a feature branch (main)" (`known-weak/f6`) | confirmed |
| F7 | **High** | The gate didn't run correctly under macOS `sh` (bash 3.2): here-documents with backticks inside `$( )` in checks 6 and 10 (and this slice's first glob code). Found by David's run on macOS: 7/36 | **fixed in this slice** (amendment 8); a macOS CI job now guards it |

F1 and F6 mean two of the gate's "facts" fail open today. Each needs its own contract; the fixtures will flip deliberately when fixed.

## Decisions taken in EXECUTE

- `setup-harness-kit.sh` creates `docs/harness/` only where no legacy state exists, otherwise prints how to migrate; creating it beside legacy state would have made the gate read an empty folder (CON-5). Checked by hand on a fresh and a legacy temp repo.
- FEATURES.json: 10 ERD seed entries appended as text (80 lines added, 0 removed); a JSON rewrite was tried first, churned unrelated escapes, and was reverted.

## Resolved holds

1. **D1-R:** David kept committed state with safeguards (amendment 4): CODEOWNERS on contracts and ERDs here, the scope-growth check in slice 1b.
2. **Check 2:** David decided PASS for the five merged kit features; recorded with his authorisation in each entry's notes (amendment 6).

## Review

`docs/harness/reviews/KIT-WORKFLOW-003A1a.md` (self-review; independent review is David's on the PR).
