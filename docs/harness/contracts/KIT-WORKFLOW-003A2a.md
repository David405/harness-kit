# SPRINT CONTRACT — KIT-WORKFLOW-003A2a: fixes that prove themselves (proof, changed tests, API, claims)

**Status:** APPROVED 2026-12-19 (David: "approve", with D1–D5 as proposed; branch confirmed). **Kit:** `master` at `4baaea4` (v2.6 + slices 1a, 1b, 1c, 2 + KIT-GATES-003).

## Work-type profile (required)

- [x] `service`: `scripts/prove-fix.sh`, gate checks 19–21 and `--prove` are code with fixture tests; templates and docs are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh proof` (and all). Linux `sh` (dash) and macOS `sh` (bash 3.2) (F7, F11).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 3, **first half** (D1). Done signals **AC-11** (`prove-fix.sh`: proof tests fail on an assertion at base, pass at head) and **AC-12** (checks 19 changed tests, 20 additive API, 21 claims cite evidence). Detailed in KIT-WORKFLOW-003 as AC-V4–V7.
- **Second half, KIT-WORKFLOW-003A2b:** AC-13 (check 18 deliverable manifest, threat-model skill, findings register with honesty fields, `AGENT_LOG.md`).
- **Rules actively satisfied:** **CON-2** (no thresholds: setup-error and assertion markers are patterns, not numbers), **CON-4**, **CON-5** (v2.6 contracts skip), **CON-6**, **CON-8** (CI runs only commands the repo declares, not PR-body text), **CON-13** (proof is not overridable).

## Problem

After slices 1–2 and KIT-GATES-003 the gate checks that proof is *recorded*: a RED with a time and an exit, an evidence row per criterion. It can't tell whether the proof is real. An agent can still write "exit 1" for a test it never ran, delete an inconvenient test, rename an endpoint, or write "Fixed replay attack" in a README with nothing behind it. The Relay brief asks for exactly these proofs (KIT-WORKFLOW-003 §5.2: R-3, R-9, R-10, R-8).

## Scope — WILL do

1. **Proof block in the contract.** One line per proof test:
   `P-1 | proves: AC-2 | files: test/unit/screening.spec.ts | cmd: npx jest test/unit/screening.spec.ts`
   `files` are the proof test files (they may not exist at base); `cmd` runs them.
2. **`scripts/prove-fix.sh <contract> [--base <ref>]`.** For each P-n:
   - **base:** a clean `git worktree` at the base commit, with only the P-n `files` copied in from head. The command must exit non-zero **and** fail on an assertion: its output matches an assertion marker and no setup-error marker (D2).
   - **head:** the same command in the working tree must exit 0.
   - Prints a `## Proof` table (P-n, base exit, base verdict, head exit, SHA, UTC) ready for EVIDENCE.md, and exits 1 on any failure. The worktree is removed afterwards, also on failure.
3. **Gate `--prove`** (D3): runs `prove-fix.sh` for the active v2.7 contract when it has a proof block. Without the flag, a contract with a proof block gets `SKIP  proof (pass --prove to run …)`, so `--strict` fails it. Kit CI passes `--prove`.
4. **Check 19, changed tests:** from the diff, static, no test runner (D4): a deleted test file, a test name removed from a modified file (`it(…)`, `test(…)`, `def test_…`, `func Test…`), or a newly added skip. Each needs a row in EVIDENCE.md → `## Changed tests` (`| Test | Change | Why |`). A rename shows as removed + added and needs one row.
5. **Check 20, additive API:** the contract may declare `api-surface: <command>` (route table, OpenAPI dump, exported symbols; one entry per line). Under `--prove`, the gate runs it at base (worktree) and head: lines removed or changed fail unless an Amendments row names them; added lines pass. Declared but not run → SKIP (strict fails).
6. **Check 21, claims:** in `README.md`, `THREAT_MODEL.md` (if present) and lines added to them in this change, any line with a claim word (fixed, mitigated, verified, blocked, prevented, secured, resolved) must cite an ID (`AC-n`, `F-n`, `P-n`) that has a `Pass` row in this contract's evidence (Criteria, Proof or Findings). Only **lines added since base** are linted, so existing READMEs don't turn red on upgrade (CON-5).
7. **Templates and docs:** SPRINT_CONTRACT gains the proof block and `api-surface:`; EVIDENCE gains `## Proof` and `## Changed tests`; sprint-contract SKILL (when to name proof tests); REVIEW §0 (rerun one proof at base); README; AGENTS template (markers override, D2).
8. **Fixture "vulnerable service":** a tiny repo whose base has an address-screening bug: a real proof test fails on an assertion at base, passes at head; a fake proof (imports a module that only exists at head) is rejected; a proof that already passes at base is rejected.

## Scope — will NOT do (this sprint)

- Check 18 manifest, threat-model skill, findings register, AGENT_LOG: KIT-WORKFLOW-003A2b.
- Running a test runner to build an inventory for check 19 (static diff only; `test-inventory.sh` stays the reviewer's tool).
- Lint of PR bodies for check 21: the gate has no PR body locally; CI could add it later.
- Mutation testing; proving a proof test is *sufficient*, only that it fails then passes.
- Any consumer change (CON-10). Relay is not started (see D5).

## Target

- **Repo:** `David405/harness-kit`.

## Branch (feature branch — mandatory)

**Proposed:** `feat/kit-027-s3-proof`, from `master` at `4baaea4`. Created locally; it also records the PASS of KIT-WORKFLOW-003A1c and KIT-GATES-003 (David, 2026-12-19).

## Decisions (D1–D5 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | Slice size | **Split slice 3**: this contract (AC-11, AC-12), then KIT-WORKFLOW-003A2b (AC-13). Ledger: `KIT-WORKFLOW-003A2` becomes A2a + A2b | One contract for all eight controls (about twice the size of 1c, one long review) | Locked (David, 2026-12-19) |
| D2 | What counts as "failed on an assertion" | Kit marker lists, repo-overridable in the AGENTS.md `tests` block: setup errors (`Cannot find module`, `ModuleNotFoundError`, `ImportError`, `SyntaxError`, `error TS`, `command not found`, `No tests found`, `ENOENT`) reject; assertion markers (`AssertionError`, `expect(`, `Expected`, `assert`, `--- FAIL`, `panicked at`) are required | Exit code only (accepts a missing file as a failing proof, the hole AC-V4 exists to close) | Locked (David, 2026-12-19) |
| D3 | Where proof runs | Only under `--prove` (it runs repo code at base, like `--run-verify`); kit CI passes it; strict fails a declared-but-unrun proof | Always run it in the gate (slow; runs code on every local gate run) | Locked (David, 2026-12-19) |
| D4 | Check 19 source | Static diff of test files (cheap, no runner) | Runner inventory at base and head (needs the project's toolchain in the gate) | Locked (David, 2026-12-19) |
| D5 | Relay dependency (ERD D8: "Relay item 1, code repo, deadline … before slice 3 is scheduled") | Build 3a now against the fixture "vulnerable service"; Relay goes through intake when you send item 1 and the code | Wait for Relay item 1 before building | Locked (David, 2026-12-19) |

## Tests first

### BASELINE
2026-12-19T13:05:49Z: `bash tests/run.sh` at `4baaea4`: **125/125**, before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T13:06:51Z: `bash tests/run.sh proof` against the unchanged `4baaea4` gate, exit 1, **1/30 passed**, no SETUP-ERROR. Gate cases exited 2 (`--prove` unknown) or lacked the expected PASS/FAIL/SKIP line; `prove-fix.sh` cases lacked every expected line (script missing). The one pass, `pf05-worktree-cleaned`, is trivially true while nothing creates a worktree; it guards cleanup once `prove-fix.sh` exists. `k07-inline-code-ignored` (amendment 4) failed against this branch's gate before the fix: 2026-12-19T13:18:40Z, exit 1, 0/1.

### GREEN
2026-12-19T13:16:47Z: `bash tests/run.sh` **156/156** (125 earlier unchanged + 31 new), under `sh`, `dash`, `bash --posix` and a symlinked `TMPDIR`; no worktree or temp checkout left behind. Evidence: `docs/harness/evidence/KIT-WORKFLOW-003A2a.md`.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures planned (CON-6): **prove-fix** `real-exploit` (pass), `fake-proof-import` (rejected), `already-passes-at-base` (rejected), `fails-at-head` (rejected), `worktree-cleaned`; **gate** `prove-skips-without-flag`, `prove-runs-with-flag`, `no-proof-block-silent`; **check 19** `deleted-test-fails`, `deleted-test-with-row`, `removed-name-fails`, `rename-one-row`, `added-skip-fails`, `no-test-changes`; **check 20** `renamed-endpoint-fails`, `new-endpoint-passes`, `removal-amended-passes`, `api-declared-not-run-skips`; **check 21** `claim-without-id-fails`, `claim-with-passing-id`, `claim-id-without-evidence`, `old-readme-lines-ignored`, `no-claims`; `v26-contract-skips`.

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/prove-fix.sh` | proof at base and head | new |
| `scripts/harness_proof.py` | proof block, check 19, 20, 21 parsing | new |
| `scripts/verify-harness.sh` | `--prove`; checks 19–21 | [GROUNDED] |
| `tests/fixtures/proof/**` | fixtures | new |
| `tests/lib.sh` | vulnerable-service fixture helpers | [GROUNDED] |
| `skills/sprint-contract/templates/SPRINT_CONTRACT.md` | proof block, `api-surface:` | [GROUNDED] |
| `skills/sprint-contract/templates/EVIDENCE.md` | `## Proof`, `## Changed tests` | [GROUNDED] |
| `skills/sprint-contract/SKILL.md` | naming proof tests | [GROUNDED] |
| `skills/harness-review/templates/REVIEW.md` | §0: rerun one proof at base | [GROUNDED] |
| `skills/harness-onboard/templates/AGENTS.md` | marker overrides | [GROUNDED] |
| `README.md` | proof controls | [GROUNDED] |
| `.github/workflows/harness.yml` | `--prove` | [GROUNDED] |
| `FEATURES.json` | A2 → A2a + A2b; status | [GROUNDED] |
| `FEATURES.archive.json` | 1c and KIT-GATES-003 PASS | [GROUNDED] |
| `docs/harness/contracts/KIT-WORKFLOW-003A2a.md` | this contract | new |
| `docs/harness/evidence/KIT-WORKFLOW-003A2a.md` | evidence | new |
| `docs/harness/reviews/KIT-WORKFLOW-003A2a.md` | self-review | new |
| `docs/harness/STATE.md` | current contract (bookkeeping) | [GROUNDED] |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#3 | traces: AC-11, R-1 | observable: prove-fix.sh on the vulnerable-service fixture: the real proof fails on an assertion at base and passes at head (exit 0, Proof table printed); a proof that fails at base only on a missing import, one that already passes at base, and one that fails at head are each rejected (exit 1) with the reason; no worktree is left behind
AC-2 | slice: ERD-KIT-027#3 | traces: AC-11, CON-8, CON-13 | observable: the gate with --prove runs the active contract's proofs; without it a contract with a proof block prints SKIP proof with the reason and --strict fails; a contract without one prints nothing about proof
AC-3 | slice: ERD-KIT-027#3 | traces: AC-12, R-1 | observable: check 19 fails a deleted test file, a removed test name and a new skip that have no Changed tests row, and passes them with one; a rename needs one row
AC-4 | slice: ERD-KIT-027#3 | traces: AC-12, R-1 | observable: check 20 under --prove fails a renamed endpoint, passes a new endpoint, passes a removal named in an Amendments row; a declared api-surface without --prove skips with the reason
AC-5 | slice: ERD-KIT-027#3 | traces: AC-12, R-1, CON-5 | observable: check 21 fails an added README line "Fixed replay attack" with no ID and one citing an ID with no Pass evidence row; passes it citing a passing ID; ignores lines that existed at base
AC-6 | slice: ERD-KIT-027#3 | traces: AC-11, AC-12, CON-5 | observable: a pre-2.7 contract skips checks 19-21 and proof with the reason; templates, SKILL, REVIEW, AGENTS template and README describe the proof block, api-surface, Proof and Changed tests sections
AC-7 | slice: ERD-KIT-027#3 | traces: AC-11, CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos job; ./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove green on the branch
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (fixture and gate results)
- [x] BASELINE before the gate edit; RED before EXECUTE (check 8)
- [x] Portability: macOS `sh` (F7, F11); `git worktree` exists in git ≥ 2.5

## Edge cases / failure modes

- A proof test that needs a fixture file also new at head: list it in `files`.
- A proof command that needs installed dependencies: the base worktree shares nothing; the command must install or point at them (documented; `node_modules` can be symlinked by the command).
- Flaky proof: prove-fix runs each side once; a flaky proof is the contract's problem and shows as a failure.
- A test moved to a new file unchanged: shows as removed + added; one Changed tests row.
- Claim words in code blocks or quoted text: lines inside fenced code are ignored.

## Threat model

`--prove` runs repository commands at base and head, the same trust as `--run-verify` and the test suite: commands come from the contract and FEATURES.json in the repo, never a PR body; the CI job is read-only. A proof can still be weak (it fails at base for the right reason but tests too little); the reviewer judges sufficiency (REVIEW §0). Markers are patterns an agent could game (print "AssertionError" and exit 1); the rerun is in CI, where the agent can't edit the output, and the reviewer reads the test.

## Blocking questions (gates)

None. Approved with D1–D5 and the branch, 2026-12-19.

## FEATURES.json entry

`KIT-WORKFLOW-003A2a`, verify `bash tests/run.sh proof`, FAIL → PENDING_REVIEW by the executor when green; `KIT-WORKFLOW-003A2b` added as FAIL. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. Checks 19 and 21 read the evidence file, so like check 15 they skip while the feature is FAIL (work in progress) and run from PENDING_REVIEW; a pre-2.7 contract prints one SKIP each for checks 19, 20 and 21 | Without it, every gate run during EXECUTE fails before the evidence exists | executor, recorded for review |
| 2026-12-19 | 2. The setup-error list (D2) also has `No such file or directory` (the POSIX wording of `ENOENT`); a base failure with no assertion marker and no setup marker is rejected as "no assertion in its output" | A proof test missing at base, run by path, prints that rather than `ENOENT`; an exit code alone is what D2 rejects | executor, recorded for review |
| 2026-12-19 | 4. Check 21 ignores words inside inline code (`` `fixed` ``), as it already ignored fenced code; fixture k07 | Found by the gate on this change's own README: text describing the claim words was read as claims. Inline code names a word; it doesn't claim | executor, recorded for review |
| 2026-12-19 | 3. `prove-fix.sh` with no proof block prints `SKIP  proof (… has no proof block)` and exits 0; `api-surface` failing to run at base or head fails check 20 with both exit codes | Edge cases the scope didn't name | executor, recorded for review |
