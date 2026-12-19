# SPRINT CONTRACT — KIT-WORKFLOW-003A1b: requirements trace to slices and contracts

**Status:** APPROVED 2026-12-19 (David: "approve"; branch confirmed). **Kit:** `master` at `0bba478` (v2.6 + slice 1a).

## Work-type profile (required)

- [x] `service`: gate check 14 and the check 7 changes are code with fixture tests; the templates are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh trace` (and all). Must pass on Linux `sh` (dash) **and** macOS `sh` (bash 3.2): no here-document holding backticks inside `$( )` (F7).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 1b. Inherits done signals **AC-1** (intake in ERD S0), **AC-2** (Constraints and Rules), **AC-3** (check 14, D10), **AC-4** (criteria block, amendments, containment via amendments), and the **D1-R safeguard (b)** (scope growth).
- **Inherited rules:** CON-1 to CON-13. Actively satisfied: **CON-3** (gate what a command can check), **CON-5** (contracts without a criteria block keep v2.6 behaviour), **CON-6** (fixtures), **CON-11** (stable IDs).

## Scope — WILL do

1. **ERD template** (`skills/erd-authoring/templates/ERD.md`) gains, in this order after the Executive Summary:
   - `## Intake` (S0): a requirements table `| R-n | Source | Quote | Type | Explicit/Implied |` with the source quoted verbatim; an optional `### Rubric` table; an `### Ambiguity log` (`| # | Ambiguity | Default assumption | Cost if wrong |`); and the stop rule: a line starting `BLOCKED: missing input` while anything required is missing.
   - `## Constraints and Rules`: `| CON-n | Rule | Enforced by |`. Contracts inherit these by ID and may not weaken them.
   - The Acceptance Criteria table gains a **Traces** column listing the R-n each AC covers.
2. **`erd-authoring` SKILL.md:** S0 Frame produces the Intake (D11). The skill states D10: every build contract cites an ERD slice; work inside an existing ERD adds a slice by amendment; `hotfix`, `ops-docs` and audit profiles may cite `slice: none`.
3. **Contract template** (`SPRINT_CONTRACT.md`): success criteria go in a fenced `criteria` block, one line per AC: `AC-n | slice: <ERD-ID>#<slice> | traces: <IDs> | observable: <text>`. It gets an `## Amendments` table (`| Date | Change | Reason | Approved by |`). `sprint-contract` SKILL.md explains both.
4. **Gate check 14 (traceability)**, for any active contract that has a `criteria` block:
   - every line parses;
   - `<ERD-ID>` resolves to `<state>/erd/<ERD-ID>.md`, and `<slice>` is the first cell of a row in that ERD's slices table;
   - every traced ID is defined in that ERD (first cell of a table row, or a `- **ID**` bullet);
   - inside the ERD, every `R-n` from the Intake is traced by at least one ERD AC row (forward direction), and the ERD has no `BLOCKED: missing input` line;
   - `slice: none` only under an exempt profile.

   A contract **without** a `criteria` block skips check 14 with the reason printed (CON-5).
5. **Check 7 for v2.7 contracts** (those with a `criteria` block):
   - **Declared means declared:** a changed file counts only if an Impact map row or an Amendments row names it, exactly or by glob. A mention in prose no longer counts, which fixes F3 for v2.7 contracts. Legacy contracts keep the old substring match, so fixture `known-weak/f3` still pins them.
   - **Scope growth (safeguard b):** when the contract file exists at the base commit, any Impact map path added since base must also appear in an Amendments row, or the check fails ("impact map grew without an amendment"). A contract first added in this PR is new scope; it is visible to the reviewer in the PR, so the check passes.
6. **Dogfood:** ERD-KIT-027 gains an `## Intake` with R-1…R-9 quoting David's instructions (dated), and its AC table gains the Traces column. This contract uses a `criteria` block and must pass check 14 itself.
7. **Carried along:** the slice 1a PASS record (FEATURES.json + STATE.md, already prepared on `chore/kit-record-a1a-pass`).
8. `harness-review` §0 step: read check 14's output, and look at any amendment that widened scope.

## Scope — will NOT do (this sprint)

- EVIDENCE.md and checks 15–17: slice 1c.
- Fixing F1 (predicted RED passes), F4 and F6 (`origin/HEAD` fallback): separate contracts, before slice 3 as recommended. F3 is fixed **only** for v2.7 contracts.
- Upgrading `actions/checkout@v4` (the Node 20 notice): a one-line change, kept for slice 1c so this diff stays about traceability.
- Retrofitting criteria blocks into old contracts, or ERDs other than ERD-KIT-027.

## Target

- **Repo:** `David405/harness-kit`. No consumer repo is touched (CON-10).

## Branch (feature branch — mandatory)

**Proposed:** `feat/kit-027-s1b-traceability`, from `master` at `0bba478`, including the two-file PASS record from `chore/kit-record-a1a-pass`. Not created until David confirms.

## Decisions

| Topic | Decision | Status |
|---|---|---|
| Where ERDs live | `<state>/erd/<ERD-ID>.md` (state resolved as in slice 1a) | Locked |
| Which contracts check 14 applies to | Those with a `criteria` block; others skip with a reason | Locked (CON-5) |
| Definition of an ID | First cell of a Markdown table row, or a `- **ID**` bullet | Locked |
| Scope-growth baseline | The contract file as of `--base` (CI: the PR base) | Locked |
| Check numbering | Traceability is check 14; scope growth is part of check 7 (it is a containment rule) | Locked |
| A new contract in the PR | Not "growth": its whole scope is new and visible in the diff | Locked |

## Tests first (TDD — mandatory for behaviour changes)

### BASELINE
`bash tests/run.sh` at `0bba478`: 36/36. Recorded with the SHA before any gate edit.

### RED (recorded before EXECUTE)
New fixtures under `tests/fixtures/trace/` run against the `0bba478` gate. Each must fail **on its expectation**, not on setup:
- `trace-ok`: expects `PASS  traceability`. Missing: check 14 doesn't exist.
- `orphan-r`, `unknown-trace-id`, `missing-erd`, `missing-slice`, `malformed-line`, `blocked-erd`, `no-slice-build-profile`: each expects `exit=1` and a `FAIL  traceability: …` line. The current gate exits 0.
- `v27-prose-mention-not-declared`: expects `exit=1` from check 7. The current substring match passes it.
- `impact-map-grew-without-amendment`: expects `exit=1`. The current gate passes it.

### GREEN
All fixtures pass, on Linux and in the macOS CI job. Characterization 30/30 unchanged.

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/verify-harness.sh` | check 14; check 7 v2.7 matching and scope growth | [GROUNDED] |
| `tests/fixtures/trace/**` | fixtures for check 14 and the check 7 changes | new |
| `tests/lib.sh` | helpers for ERD and v2.7 contract fixtures | [GROUNDED] |
| `skills/erd-authoring/SKILL.md` | S0 Intake; D10 | [GROUNDED] |
| `skills/erd-authoring/templates/ERD.md` | Intake; Constraints and Rules; Traces column | [GROUNDED] |
| `skills/sprint-contract/SKILL.md` | criteria block; amendments; slice citation | [GROUNDED] |
| `skills/sprint-contract/templates/SPRINT_CONTRACT.md` | criteria block; Amendments table | [GROUNDED] |
| `skills/harness-review/templates/REVIEW.md` | §0 traceability and amendment review | [GROUNDED] |
| `README.md` | flow, check 14 | [GROUNDED] |
| `docs/harness/erd/ERD-KIT-027.md` | Intake R-1…R-9; Traces column | [GROUNDED] |
| `docs/harness/contracts/KIT-WORKFLOW-003A1b.md` | this contract | new |
| `docs/harness/evidence/KIT-WORKFLOW-003A1b.md` | evidence | new |
| `docs/harness/reviews/KIT-WORKFLOW-003A1b.md` | review record | new |
| `docs/harness/STATE.md` | current contract; A1a PASS record | [GROUNDED] |
| `FEATURES.json` | A1a PASS record; 1b status | [GROUNDED] |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#1b | traces: AC-1, AC-2, R-3 | observable: ERD.md template has Intake (R table, Ambiguity log, BLOCKED rule), Constraints and Rules (CON table), and a Traces column; erd-authoring SKILL.md S0 produces the Intake and states D10
AC-2 | slice: ERD-KIT-027#1b | traces: AC-4, R-1 | observable: SPRINT_CONTRACT.md has the criteria block format and an Amendments table; sprint-contract SKILL.md explains both
AC-3 | slice: ERD-KIT-027#1b | traces: AC-3, R-1, CON-11 | observable: fixture trace/trace-ok prints "PASS  traceability" and exits 0
AC-4 | slice: ERD-KIT-027#1b | traces: AC-3, R-1 | observable: fixtures orphan-r, unknown-trace-id, missing-erd, missing-slice, malformed-line, blocked-erd, no-slice-build-profile each exit 1 with a FAIL traceability line naming the problem
AC-5 | slice: ERD-KIT-027#1b | traces: AC-3, D10 | observable: fixture trace/exempt-profile-slice-none passes check 14
AC-6 | slice: ERD-KIT-027#1b | traces: CON-5, AC-17 | observable: a contract without a criteria block prints "SKIP  traceability (pre-2.7 contract: no criteria block)"; characterization 30/30 unchanged, including known-weak/f3
AC-7 | slice: ERD-KIT-027#1b | traces: AC-4, R-1 | observable: v2.7 contract: a file mentioned only in prose fails check 7; the same file named in an Amendments row passes
AC-8 | slice: ERD-KIT-027#1b | traces: D1, R-1 | observable: contract at base + new impact-map row at head without an amendment fails check 7 with "impact map grew without an amendment"; with a matching Amendments row it passes; a contract added in the PR passes
AC-9 | slice: ERD-KIT-027#1b | traces: AC-1, R-3, R-9 | observable: ERD-KIT-027 has Intake R-1..R-9 with verbatim quotes, every R traced by an ERD AC; this contract passes check 14; ./scripts/verify-harness.sh --strict green on the branch
AC-10 | slice: ERD-KIT-027#1b | traces: CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos CI job; shellcheck clean; no new tool dependencies
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (all ten are fixture or grep results)
- [x] BASELINE before the gate edit; RED before EXECUTE
- [ ] http-api / solidity gates: N/A
- [x] Portability: macOS `sh` (F7 rule above)

## Edge cases / failure modes

- An ERD that's mid-authoring (S0–S3 not yet approved) can be cited, but its `BLOCKED:` lines fail check 14. That's intended: no contract before missing inputs are resolved.
- Two ERDs with the same slice ID: the ERD-ID in the citation disambiguates.
- A contract renamed in the PR: scope growth compares by the contract's feature ID (file name), so a rename shows as a new contract. The reviewer sees the rename in the diff.
- Amendments that *remove* paths are allowed; only growth needs a row.

## Threat model

The control being added is the safeguard against an agent widening its own contract (D1-R). Its own weakness: the agent can also write the Amendments row. That's deliberate. The amendment is then **visible** as a dated row with an "Approved by" cell in the PR diff, where the human reviewer reads it, instead of being a silent edit. Who actually approved it is something only a human-held review proves (CODEOWNERS once D5 gives the agent its own identity); the gate's job is to make the change impossible to miss.

## Blocking questions (gates)

1. Approve this contract.
2. Confirm feature branch `feat/kit-027-s1b-traceability` (yes, or another name).

## FEATURES.json entry

`KIT-WORKFLOW-003A1b`, verify `bash tests/run.sh trace`, FAIL → PENDING_REVIEW by the executor when green. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. New file `scripts/harness_trace.py` holds check 14 and the v2.7 check 7 logic; the gate calls it | Markdown table parsing in shell would need here-documents inside `$( )`, which break macOS `sh` (F7); a helper is portable and testable | executor, recorded for review |
| 2026-12-19 | 2. For v2.7 contracts, containment always allows the contract's own bookkeeping: the contract, `STATE.md`, and its `evidence/` and `reviews/` files. `FEATURES.json` still must be declared. The contract stays under the scope-growth check | Found by RED fixtures: with committed state every PR touches these, so every contract would have to declare itself | executor, recorded for review |
| 2026-12-19 | 3. `skills/harness-onboard/templates/AGENTS.md`: fix the legacy path (slice 1a's bulk replace turned `skills/.harness/contracts/` into `docs/harness/contracts/`; same fix in `REVIEW.md` step 0) | Defect from slice 1a found while editing REVIEW.md | executor, recorded for review |
