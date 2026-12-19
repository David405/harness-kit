# EVIDENCE — KIT-WORKFLOW-003A2a

Branch `feat/kit-027-s3-proof` from `master` at `4baaea4`. Uncommitted until David publishes; gate runs used a scratch commit in a throwaway copy.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh proof` → pf01–pf06 (`cmd` runs `scripts/prove-fix.sh`) | 0 | real exploit: `PASS  proof P-1: fails at base on an assertion (exit 1), passes at head` and the Proof table; fake (import): `at base it fails on a setup error (ModuleNotFoundError), not an assertion`; already passes at base; fails at head; each exit 1; `git worktree list` back to 1 | 4baaea4 | 2026-12-19T13:16:47Z | Pass | RED first |
| AC-2 | `bash tests/run.sh proof` → g01–g05 | 0 | without `--prove`: `SKIP  proof (P-1: pass --prove …)`, `--strict` FAILs it; with `--prove` it runs and a fake proof fails the gate; no proof block prints nothing about proof | 4baaea4 | 2026-12-19T13:16:47Z | Pass | D3 |
| AC-3 | `bash tests/run.sh proof` → c01–c08 | 0 | deleted file, removed name, added skip and moved file each FAIL without a row, PASS with one; a rename needs one row; FAIL-status feature skips | 4baaea4 | 2026-12-19T13:16:47Z | Pass | D4; amendment 1 |
| AC-4 | `bash tests/run.sh proof` → a01–a04 | 0 | `FAIL  api surface: removed or changed since base: POST /broadcast`; new endpoint passes; removal named in an Amendments row passes; declared without `--prove` skips | 4baaea4 | 2026-12-19T13:16:47Z | Pass | |
| AC-5 | `bash tests/run.sh proof` → k01–k07 | 0 | `README.md:2 claims without an ID: Fixed replay attack.`; `cites F-3, which has no passing evidence row`; citing a Pass AC or a proven P passes; base lines, fenced code and inline-code mentions ignored | 4baaea4 | 2026-12-19T13:16:47Z | Pass | CON-5 |
| AC-6 | `bash tests/run.sh proof` → v26-contract-skips; read the templates, SKILL, REVIEW, AGENTS template, README | 0 | three SKIP lines (19, 20, 21) for a pre-2.7 contract; proof block, `api-surface:`, `## Proof`, `## Changed tests`, REVIEW 9b, marker overrides documented | 4baaea4 | 2026-12-19T13:16:47Z | Pass | |
| AC-7 | `bash tests/run.sh` (sh, dash, `bash --posix`, symlinked TMPDIR); self-test; shellcheck; `./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove` | 0 · 1 · 0 · 0 | 156/156 each; self-test exits 1; shellcheck clean; strict gate green, 0 skipped | 4baaea4 | 2026-12-19T13:20Z | Pass (local) | **macOS CI job confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T13:05:49Z at `4baaea4`: 125/125.
- **RED** 2026-12-19T13:06:51Z: `bash tests/run.sh proof` against the `4baaea4` gate, exit 1, 1/30; no SETUP-ERROR (pf05 is trivially true before `prove-fix.sh` exists).
- **GREEN** 2026-12-19T13:22Z: 156/156 (125 + 31). The 30 planned cases passed on the first implementation run.
- **Check 21 on this change** (first strict run, 13:17Z) failed on the kit's own README: "Fixes carry their own proof" read as a claim, and prose naming the claim words was read as claims. Fixed the README wording, and check 21 now ignores inline code (amendment 4); `k07` was RED (0/1, 13:18:40Z) before that.

## Changed tests

| Test | Change | Why |
|---|---|---|

## Log

- **Ledger**: KIT-WORKFLOW-003A1c and KIT-GATES-003 recorded PASS (David, "proceed") and archived; `KIT-WORKFLOW-003A2` split into A2a (this) and A2b (D1).
- **`scripts/harness_proof.py`** (new): proof block and `api-surface:` parsing; `prove` (base worktree with only the proof files copied in; base verdict passes / setup / assertion / unclear; head must exit 0); `api` (line sets at base and head; removals need the line in an Amendments row); `pending` (SKIP lines without `--prove`); `changed` (check 19 from `git diff -M`: deleted, renamed or moved test files, removed test names, added skips; rows in `## Changed tests`); `claims` (check 21: lines added since base in README.md / THREAT_MODEL.md, outside code fences, with a claim word, must cite AC/F/P IDs that pass in the evidence). Worktree removed and pruned on every path. Writes no bytecode.
- **`scripts/prove-fix.sh`** (new): standalone wrapper; prints verdicts and a `## Proof` table; exit 1 on failure.
- **`scripts/verify-harness.sh`**: `--prove`; checks 19 and 21 after check 15; proof and check 20 under `--prove`, else SKIP lines when declared; `run_py` generalises `run_ev`.
- **Fixture "vulnerable service"** (`tests/lib.sh`): `screen()` lets a sanctioned address through at base; proof variants real / fake (imports a module only at head) / already-passing; 30 cases under `tests/fixtures/proof/`.
- **Docs**: SPRINT_CONTRACT (proof block, `api-surface:`), EVIDENCE (`## Proof`, `## Changed tests`), sprint-contract SKILL, REVIEW §0 9b, AGENTS template (marker overrides), README.
- **CI**: the verify step passes `--prove`.
- **Dogfood**: this change's own README addition passes check 21 after the fix above; no kit test was changed, so check 19 passes with none.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F15 | Low | Check 21 read prose naming the claim words as claims (found on this change's README) | fixed here (amendment 4, k07) |
| F2 | Medium | Check 1 accepts prose as a runnable `verify` (`known-weak/f2`) | still open; `--run-verify` catches it in CI for the active feature |

## Decisions taken in EXECUTE

Amendments 1–3 in the contract.
