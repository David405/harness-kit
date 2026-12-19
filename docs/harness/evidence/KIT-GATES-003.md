# EVIDENCE — KIT-GATES-003

Branch `fix/kit-gate-f1-f4-f6` from `master` at `99bd37f`. Uncommitted until David publishes; gate runs used a scratch commit in a throwaway copy.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh gates` → red01–red05, red09 | 0 | real run → `PASS  RED: recorded run (2026-12-19T10:00:00Z, exit 1)` (prose and template formats); prediction → `not a recorded run: no date-time; no non-zero exit`; unfilled template → `unfilled placeholder(s): <ISO-8601>, <exact command>, …`; no time / exit 0 each named | 99bd37f | 2026-12-19T12:06:59Z | Pass | RED first |
| AC-2 | `bash tests/run.sh gates` → red06–red08; `characterization/known-weak/f1` | 0 | N/A passes under ops-docs, fails under hotfix with the profile named; v2.6 wording `PASS  RED: recorded and failed on an assertion` unchanged | 99bd37f | 2026-12-19T12:06:59Z | Pass | D1 |
| AC-3 | `bash tests/run.sh gates` → base01, base02 | 0 | no `origin/HEAD`: base is `origin/main`, check 7 runs and fails on `src-b.txt`; no remote: `SKIP  diff containment (no base: …)` | 99bd37f | 2026-12-19T12:06:59Z | Pass | F4 |
| AC-4 | `bash tests/run.sh gates` → branch01–branch04 | 0 | dirty `main`, no `origin/HEAD` → `FAIL  uncommitted implementation on the default branch (main)`; no remote → same with "guessed"; feature branch passes; `origin/HEAD` → trunk makes `main` a feature branch | 99bd37f | 2026-12-19T12:06:59Z | Pass | F6, D2 |
| AC-5 | `bash tests/run.sh` (sh, dash, `bash --posix`, symlinked TMPDIR); self-test; shellcheck; strict gate with and without `--base` | 0 · 1 · 0 · 0 | 125/125 each; self-test exits 1; shellcheck clean; `harness verify: green (0 skipped)` both ways | 99bd37f | 2026-12-19T12:09Z | Pass (local) | **macOS CI job confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T11:57:17Z at `99bd37f`: `bash tests/run.sh` → 112/112.
- **RED** 2026-12-19T11:58:01Z: `bash tests/run.sh gates` against the `99bd37f` gate, exit 1, 3/15; no SETUP-ERROR; the 3 passes are guards already true (red08, branch03, branch04).
- **GREEN** 2026-12-19T12:06:59Z: 125/125 (112 − 2 retired + 15 new).

## Log

- **Reproduced first** on `99bd37f` in a scratch clone with `origin/HEAD` removed: base printed as `origin/HEAD⏎origin/master` (F4), default branch read as `HEAD` (F6). F1: the contract template's unfilled RED block matches check 8's "assertion" pattern.
- **`scripts/verify-harness.sh`**: new `default_ref()` (symbolic-ref of `origin/HEAD` if it resolves, else `origin/main`, else `origin/master`, else empty; always one line). `gate_base` uses it; check 7 uses `gate_base` and skips with the reason when there's no base; check 9 uses it and, when unknown, treats `main`/`master` as default and says so. Check 8 calls the helper for v2.7 contracts; v2.6 path untouched.
- **`scripts/harness_evidence.py`**: `red <contract>`: N/A only for no-behaviour profiles; rejects `<…>` placeholders; needs an ISO date-time and a non-zero exit (`exit 1`, `exit=1`, `Exit code:` `` `1` ``).
- **Template**: SPRINT_CONTRACT's RED block states the rule.
- **Fixtures**: 15 under `tests/fixtures/gates/`; helpers in `tests/lib.sh`; `contract27`'s RED gains a date-time (amendment 1); known-weak f4/f6 retired (amendment 2), covered by base02/branch02.
- **Dogfood**: this contract's RED passes: `PASS RED: recorded run (2026-12-19T11:58:01Z, exit 1)`.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F1 | High | Check 8 accepted a predicted or template RED | fixed for v2.7 (D1); v2.6 still weak (`known-weak/f1`) until ONBOARD |
| F4 | Medium | Two-line base with no `origin/HEAD` | fixed |
| F6 | High | Dirty default branch passed as a feature branch with no `origin/HEAD` | fixed |
| F2 | Medium | Check 1 accepts prose as a runnable `verify` (`known-weak/f2`) | still open; `--run-verify` (1c) catches it in CI for the active feature |

## Decisions taken in EXECUTE

Amendments 1–2 in the contract.
