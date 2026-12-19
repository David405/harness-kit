# SPRINT CONTRACT — KIT-ONBOARD-027B: triage the ledger; fingerprint what was already wrong

**Status:** APPROVED 2026-12-19 (David: "approve", with D1–D4 as proposed; branch confirmed). **Kit:** `master` at `bc0fe5a` (v2.7-rc: slices 1a–3b, 7a + KIT-GATES-003).

## Work-type profile (required)

- [x] `service`: `onboard.sh triage` and `fingerprint`, the shared fingerprint code and gate check 25 are code with fixture tests; the skill text and templates are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh onboard-ledger` (and all). Linux `sh` (dash) and macOS `sh` (bash 3.2) (F7, F11).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 7, **second half** (7a D1). Done signal **AC-19**'s remaining parts: "ledger triaged; pre-existing findings fingerprinted".
- **Feeds slice 6:** the daily review reads the fingerprints recorded here, "so historical debt is never reported as new" (ERD slice 6 row). Fingerprint and ledger format follow KIT-WORKFLOW-003 §6.2–6.4, so slice 6 builds on this code rather than redefining it.
- **Requirements:** **R-4** (onboarding learns the repo), **R-5** ("does not repeat old findings or create duplicate reports"), **R-9** (tasks, findings and verification results stay current and traceable).
- **Rules actively satisfied:** **CON-4**, **CON-6**, **CON-7** (triage proposes; PASS and ledger edits are the human's), **CON-8** (repo files and lint output are data), **CON-11** (`REV-nnnn` IDs, never reused).

## Problem

A repo arriving at the kit has two kinds of history the kit can't see. **Its ledger:** pandapay-be has about 155 features at PENDING_REVIEW with no record of which were merged, reviewed or abandoned; check 16 would flag them all as stale, and nothing helps a human sort them. **Its known problems:** lint warnings, TODOs, audit notes, failing checks that report-only mode surfaces. Without a record of what was already wrong on day one, the daily review (slice 6) would report years of debt as new findings on its first run, and every run after.

## Scope — WILL do

1. **O4 Triage:** `scripts/onboard.sh triage` reads `FEATURES.json` (and the archive if present) and writes `<state>/onboard/LEDGER_TRIAGE.md`, one row per open entry with the facts that decide it:
   - contract file exists? evidence file exists? the contract on the default branch, and merged when (first commit that added it)? last commit mentioning the ID?
   - a **proposal**: `propose PASS` (merged, has evidence) · `keep PENDING_REVIEW` (open work) · `propose FAIL` (no contract, never merged) · `needs a look` (merged long ago, no evidence), with the reason;
   - PASS entries without `passedAt`/`mergeSha`/`reviewRef`, listed as the `pre-2.7` set the archive adoption will mark (1c amendment 2);
   - a **Decision** column left empty for the human.
   It never edits `FEATURES.json`; applying the decisions is a separate change that records "on <human>'s decision" (CON-7).
2. **Shared fingerprint code** `scripts/harness_findings.py`: `fp = sha256(category | path | symbol | normalized_snippet_hash)`; the snippet is normalised by dropping whitespace and comments (`//`, `#`, `/* */`, `--`); **line numbers are never part of it**. Events ledger `<state>/reviews/findings.events.jsonl` (append-only, one JSON event per line); `REV-nnnn` IDs.
3. **O5 Fingerprint:** `scripts/onboard.sh fingerprint <input>` records each pre-existing finding as a `baseline` event. Input is either findings JSON in the §6.2 schema (`category, file, symbol, snippet, claim, severity`) or plain lint output (`path:line[:col]: message`), where the adapter takes the flagged line as the snippet and the nearest enclosing `function`/`def`/`func`/`class` above it as the symbol. Re-running on the same input adds nothing (same fingerprint = same finding).
4. **`baseline` state** (D2): pre-existing, known at onboarding. Slice 6 doesn't report it as new; a human can still accept (→ a FEATURES ID) or dismiss it later.
5. **Check 25 (findings ledger):** when `findings.events.jsonl` exists, every line parses, every event's `fp` matches its fields recomputed, IDs are `REV-nnnn` and never reassigned to a different `fp`, and the file is **append-only** against base: no line removed or changed. History can't be quietly rewritten.
6. **Docs:** `harness-onboard` SKILL gains O4 and O5 with their human gates; `templates/LEDGER_TRIAGE.md` (shape); README; KIT-WORKFLOW-003 §6 stays the design reference.

## Scope — will NOT do (this sprint)

- The daily review itself (model pass, prioritisation, report, states `fixed`/`regressed`/`reopen-candidate`): slice 6.
- Following renames in `canonical_path` (`git log --follow`): slice 6, where findings outlive renames; at O5 the path is current.
- Applying triage decisions to `FEATURES.json`, or triaging pandapay-be's real ledger (CON-10; it comes after v2.7 with your decisions).
- Lint adapters beyond the generic `path:line[:col]: message` form (ESLint compact/unix, ruff, golangci-lint and tsc all print it).

## Target

- **Repo:** `David405/harness-kit`.

## Branch (feature branch — mandatory)

**Proposed:** `feat/kit-027-s7b-ledger`, from `master` at `bc0fe5a`. Created locally; it also records KIT-ONBOARD-027A PASS (David, 2026-12-19, "Yes").

## Decisions (D1–D4 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | O5 input | Findings JSON in the §6.2 schema **or** generic lint output | JSON only (every repo needs its own converter first) | Locked (David, 2026-12-19) |
| D2 | How pre-existing findings are recorded | A `baseline` state: known at onboarding, never reported as new, can still be accepted or dismissed | Record them as `open` (slice 6 would surface all historical debt on its first run) | Locked (David, 2026-12-19) |
| D3 | What triage may change | Writes a proposal file only; the human decides each row; applying it is a separate change crediting the human | Triage edits `FEATURES.json` directly for the obvious cases (faster for 155 entries, but the agent would be setting PASS) | Locked (David, 2026-12-19) |
| D4 | Check 25 append-only | Fail any removed or changed line against base | Warn only (lets an agent rewrite history with a visible note) | Locked (David, 2026-12-19) |

## Tests first

### BASELINE
2026-12-19T14:58:33Z: `bash tests/run.sh` on a clean checkout of `bc0fe5a`: **208/208**, run before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T14:55:52Z: `bash tests/run.sh onboard-ledger` against the unchanged `bc0fe5a` gate (`git diff --quiet origin/master -- scripts/` held), exit 1, **3/19 passed**, no SETUP-ERROR. None of the 3 tested anything yet: `c07-no-ledger-silent` is a guard already true; `p02` and `t03` passed only because the missing script left both sides empty or unchanged (they compare two runs). Every other case lacked its expected line.

### GREEN
`bash tests/run.sh` **227/227** (208 earlier unchanged + 19 new), under `sh`, `dash`, `bash --posix` and a symlinked `TMPDIR`. Evidence: `docs/harness/evidence/KIT-ONBOARD-027B.md`.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures planned (CON-6): **triage** `stuck-ledger` (merged + evidence → propose PASS; open contract → keep; no contract → propose FAIL; merged long ago without evidence → needs a look), `pass-without-fields-listed`, `never-edits-features`, `empty-ledger`; **fingerprint** `same-finding-moved-lines` (same fp), `whitespace-and-comments-ignored`, `different-symbol-different-fp`, `lint-input-symbol-found`, `json-input`, `rerun-adds-nothing`, `bad-input-rejected`; **check 25** `ledger-ok`, `line-removed-fails`, `line-edited-fails`, `fp-mismatch-fails`, `id-reused-fails`, `not-json-fails`, `no-ledger-silent`, `appended-passes`.

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/harness_findings.py` | fingerprint, events ledger, O5 adapters, check 25 | new |
| `scripts/harness_onboard.py` | O4 triage | [GROUNDED] |
| `scripts/onboard.sh` | `triage`, `fingerprint` | [GROUNDED] |
| `scripts/verify-harness.sh` | check 25 | [GROUNDED] |
| `tests/fixtures/onboard-ledger/**` | fixtures | new |
| `tests/lib.sh` | stuck-ledger and findings helpers | [GROUNDED] |
| `skills/harness-onboard/SKILL.md` | O4, O5 with human gates | [GROUNDED] |
| `skills/harness-onboard/templates/LEDGER_TRIAGE.md` | shape of O4 output | new |
| `README.md` | O4, O5 | [GROUNDED] |
| `FEATURES.json` | 027B status; 027A moved out | [GROUNDED] |
| `FEATURES.archive.json` | 027A PASS | [GROUNDED] |
| `docs/harness/STATE.md` | current contract (bookkeeping) | [GROUNDED] |
| `docs/harness/contracts/KIT-ONBOARD-027B.md` | this contract | new |
| `docs/harness/evidence/KIT-ONBOARD-027B.md` | evidence | new |
| `docs/harness/reviews/KIT-ONBOARD-027B.md` | self-review | new |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#7 | traces: AC-19, R-9, CON-7 | observable: onboard.sh triage on a stuck-ledger fixture writes LEDGER_TRIAGE.md with one row per open entry, its facts, and the right proposal for each of the four cases; PASS entries without proof fields are listed as the pre-2.7 set; FEATURES.json is byte-identical afterwards
AC-2 | slice: ERD-KIT-027#7 | traces: AC-19, R-5 | observable: the fingerprint of a finding is unchanged when its code moves down the file or its whitespace or comments change, and differs for a different symbol or category
AC-3 | slice: ERD-KIT-027#7 | traces: AC-19, R-5 | observable: onboard.sh fingerprint records lint output and findings JSON as baseline events with REV-nnnn IDs and the enclosing symbol; running it again on the same input adds no events; malformed input is rejected with the line
AC-4 | slice: ERD-KIT-027#7 | traces: AC-19, R-9, CON-11 | observable: check 25 passes a well-formed ledger and an appended one; a removed line, an edited line, an fp that doesn't match its fields, a REV ID reused for another fp, and a line that isn't JSON each fail; no ledger prints nothing
AC-5 | slice: ERD-KIT-027#7 | traces: AC-19, R-4 | observable: the harness-onboard SKILL describes O4 and O5 each ending at a human gate; LEDGER_TRIAGE template exists; README describes triage and fingerprints
AC-6 | slice: ERD-KIT-027#7 | traces: AC-19, CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos job; ./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove green on the branch
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (fixture and gate results)
- [x] BASELINE before the gate edit; RED before EXECUTE (check 8)
- [x] Portability: macOS `sh` (F7, F11)

## Edge cases / failure modes

- Two identical lint findings in the same function (same rule, same line text): one fingerprint, one event; the count is the finding's, not the ledger's.
- A finding at file level with no enclosing symbol: symbol `<file>`.
- Lint output with Windows paths or ANSI colour: colour codes are stripped; backslashes are normalised to `/`.
- A ledger entry whose contract was renamed: triage reports "no contract" with the ID, the human decides.
- 155 entries: triage is one `git log` per entry; fine at that size, noted for larger ledgers.

## Threat model

Triage proposes from facts in git; it can't tell a merged-but-wrong feature from a good one, so a `propose PASS` is a prompt for the human, never a PASS. Fingerprinting trusts its input: an agent could fingerprint a real bug as `baseline` to hide it from slice 6. Mitigations: O5 ends at a human gate showing every baseline event; the ledger is append-only (check 25), so a baseline can't be added later without appearing in that change's diff; and baseline findings stay visible and can be accepted.

## Blocking questions (gates)

None. Approved with D1–D4 and the branch, 2026-12-19.

## FEATURES.json entry

`KIT-ONBOARD-027B`, verify `bash tests/run.sh onboard-ledger`, FAIL → PENDING_REVIEW by the executor when green. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. Ledger events store `snippet_hash` (not the snippet), so check 25 can recompute each `fp` from the event alone; the merged column in triage shows the date; FAIL entries get `keep FAIL` | Needed for check 25's fp recomputation; facts the human needs at the gate | executor, recorded for review |
| 2026-12-19 | 2. "Merged long ago without evidence" became "merged without evidence" (`needs a look`) with no age cut-off | An age cut-off is a number the kit would ship (CON-2) | executor, recorded for review |
