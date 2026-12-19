# EVIDENCE — KIT-WORKFLOW-003A1b

Branch `feat/kit-027-s1b-traceability` from `master` at `0bba478`. Uncommitted until David approves publishing; gate runs used a scratch commit in a throwaway copy (check 7 compares commits).

## Criteria

| AC | Command / check | Exit | Key result | Base | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | read `skills/erd-authoring/templates/ERD.md`, `SKILL.md` | — | Intake (R table, Rubric, Ambiguity log, BLOCKED stop rule), Constraints and Rules (CON table), AC table with Traces; S0 produces Intake; D10 stated | 0bba478 | 2026-12-19 | Pass | |
| AC-2 | read `SPRINT_CONTRACT.md`, `sprint-contract/SKILL.md` | — | criteria block format, Amendments table, step 0 (cite slice), 7a (amendments) | 0bba478 | 2026-12-19 | Pass | |
| AC-3 | `bash tests/run.sh trace` → `trace-ok` | 0 | `PASS  traceability` | 0bba478 | 2026-12-19 | Pass | RED first |
| AC-4 | `orphan-r`, `unknown-trace-id`, `missing-erd`, `missing-slice`, `malformed-line`, `blocked-erd`, `no-slice-build-profile` | 1 each | each FAIL line names its problem (R-2, R-9, ERD-NOPE, slice 9, malformed, BLOCKED, slice: none) | 0bba478 | 2026-12-19 | Pass | RED first |
| AC-5 | `exempt-profile-slice-none` | 0 | hotfix profile may cite `slice: none` | 0bba478 | 2026-12-19 | Pass | RED first |
| AC-6 | `pre27-contract-skips`; characterization | 0 | `SKIP  traceability (pre-2.7 contract: no criteria block)`; characterization 30/30 incl. `known-weak/f3` | 0bba478 | 2026-12-19 | Pass | CON-5 |
| AC-7 | `v27-prose-mention-not-declared`, `v27-amendment-declares` | 1 · 0 | prose mention no longer declares a file; an Amendments row does | 0bba478 | 2026-12-19 | Pass | F3 fixed for v2.7 contracts only |
| AC-8 | `impact-map-grew-without-amendment`, `…-with-amendment`, `new-contract-in-pr-is-not-growth` | 1 · 0 · 0 | "impact map grew without an amendment: src/b.ts"; passes with the row; a new contract isn't growth | 0bba478 | 2026-12-19 | Pass | D1-R safeguard (b) |
| AC-9 | `harness_trace.py trace` on this contract; strict gate on the branch | 0 · 0 | `PASS traceability (10 criteria, 1 ERD(s))`; `green (0 skipped)` under `sh` and `bash --posix` | 0bba478 | 2026-12-19T08:56:40Z | Pass | ERD-KIT-027 Intake R-1..R-9; first trace run failed all 9 (Traces edit hit no rows): check 14 caught it |
| AC-10 | `bash tests/run.sh`; `GATE_SH="bash --posix"`; self-test; shellcheck; dependency scan | 0 · 0 · 1 · 0 | 51/51 both shells; self-test catches wrong expectations; no new tools; no here-document in `$( )` | 0bba478 | 2026-12-19 | Pass (local) | **macOS CI job confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T08:51:45Z at `0bba478`: 36/36.
- **RED** 2026-12-19T08:52:38Z, the 15 new fixtures against the `0bba478` gate: 14 failed **on their expectations**, none in setup. `v27-amendment-declares` passed already (old substring match), so it serves as a regression guard rather than a RED test. Two fixtures exiting 1 on the old gate were checked: they failed because committed bookkeeping files were undeclared, which led to amendment 2.
- **GREEN**: 51/51 (36 earlier + 15 new); characterization unchanged.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F8 | Medium | Slice 1a's bulk path replace also rewrote two *legacy* path mentions (`REVIEW.md` step 0, AGENTS template) to `docs/harness/contracts/` | **fixed here** (amendment 3) |
| F9 | Low | `py_compile` during linting left `scripts/__pycache__/` in the tree; containment caught it | fixed (deleted; lint now parses with `ast`, writing nothing); the gate itself leaves 0 files |
| F1, F4, F6 | High/Med | Pre-existing gate bugs from slice 1a | still open: own contracts before slice 3 |

## Decisions taken in EXECUTE

Amendments 1–3 in the contract (helper file, bookkeeping exemption, legacy-path fix).
