# SPRINT CONTRACT — KIT-WORKFLOW-003A2b: deliverables are checked, findings are honest, agent work is disclosed

**Status:** APPROVED 2026-12-19 (David: "proceed", with D1–D4 as proposed; branch confirmed). **Kit:** `master` at `39ad5c3` (v2.6 + slices 1a–3a + KIT-GATES-003).

## Work-type profile (required)

- [x] `service`: gate checks 18 and 22, the export scan and their parsing are code with fixture tests; the threat-model skill and templates are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh deliverables` (and all). Linux `sh` (dash) and macOS `sh` (bash 3.2) (F7, F11).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 3, **second half** (split by A2a D1). Done signal **AC-13**: check 18 deliverable manifest; threat-model skill; findings register; `AGENT_LOG.md`. Detailed in KIT-WORKFLOW-003 as AC-P4, AC-P5, AC-R5, AC-T5.
- **Rules actively satisfied:** **CON-4**, **CON-5** (v2.6 contracts skip), **CON-6**, **CON-7** (human-only steps are never marked done by the agent), **CON-8** (observed content is data: an export is scanned, never run), **CON-11** (stable IDs: `D-n` for deliverables, `F-n` for findings), **CON-13**.
- **After this slice:** v2.7-rc needs only slice 7 (ONBOARD) (ERD D8).

## Problem

A take-home like Relay's is graded on deliverables, not only code: a THREAT_MODEL with set sections, README additions ("what changed", "production differences", "three alerts"), ranked findings, a disclosure of agent use with a session export, and a human step (add collaborator `julien-uneven`). Today nothing checks that a required file or section exists; a finding can be presented as confirmed with nothing reproducing it, or left without an outcome; agent work isn't attributed; and an exported session could carry a token into the submission.

## Scope — WILL do

1. **Deliverable manifest:** a ```deliverables block in the contract, one line per item, written at intake from the brief:
   `D-1 | file: THREAT_MODEL.md | sections: @threat-model`
   `D-2 | file: README.md | sections: What changed, Production differences, Alerts`
   `D-3 | file: docs/harness/findings/FX-001.md | sections: @findings`
   `D-4 | file: AGENT_LOG.md | sections: @agent-log | export: docs/session-export.md`
   `D-5 | human: add collaborator julien-uneven`
   `@name` expands to that template's required headings.
2. **Check 18 (deliverables):** every `file` exists at head and has each section as a Markdown heading (case-insensitive, any level). `human:` items print a `HUMAN  D-5: …` line and are never PASS; the check fails if the evidence marks one done (a row naming D-n with Result Pass). Runs from PENDING_REVIEW, like check 15 (FAIL → skip).
3. **Threat-model skill** `skills/threat-model/` with `templates/THREAT_MODEL.md`: Assets, Actors, Trust boundaries, Entry points, Threats (STRIDE per boundary, each with a mitigation or finding ID), Residual risk, Out of scope (deliberately unbuilt controls such as authentication are still discussed). `@threat-model` = those seven headings.
4. **Findings register** (`templates/FINDINGS.md`, at `<state>/findings/<ID>.md`): one row per finding, `| F | Severity | Location | Status | Outcome | Proof | Reason |`, ranked by severity, plus a **Checked, nothing found** list. **Check 22 (findings)**, when the manifest lists a findings file or the profile is an audit profile:
   - Status is `confirmed`, `suspected` or `rejected`; Outcome is `fixed`, `not fixed` or `accepted risk` (a rejected finding's outcome is `n/a`);
   - `confirmed` needs a Proof (a `P-n` from the contract's proof block, or a PoC path that exists);
   - `rejected`, `not fixed` and `accepted risk` need a Reason (residual risk for the last two);
   - no row without an outcome; the "Checked, nothing found" section exists (it may say "none").
   Check 21 then counts an `F-n` as passing evidence when it is `confirmed` and `fixed`.
5. **Agent log** (`templates/AGENT_LOG.md`): `| Step | Agent / model | Produced | Verified by | Corrected or rejected (why) |`. With `@agent-log`, check 18 also needs at least one row and a non-empty "Verified by" in each.
6. **Export scan:** a manifest item's `export:` file is scanned for secrets before submission (private-key blocks, `AKIA…`, `ghp_`/`github_pat_`, `xox[abpr]-`, `sk-…`, `-----BEGIN`, `Bearer <long token>`); any hit fails check 18 with the line number, never the secret.
7. **Docs:** sprint-contract SKILL (write the manifest at intake), ERD template Intake (deliverables become D-n), REVIEW §0 (deliverables and findings), README; FEATURES and evidence templates link the register.

## Scope — will NOT do (this sprint)

- The shared findings ledger across contracts and fresh-context review: slice 4.
- Changing `code-audit`'s finding template (behaviour-preserving quality audits keep their own Status field).
- Producing a threat model or findings for any real repo (Relay or pandapay-be): CON-10, and Relay item 1 hasn't arrived.
- Ranking findings automatically; the register is ranked by the author, the check only reads it.
- Redacting an export: the scan fails it; the human or agent redacts and reruns.

## Target

- **Repo:** `David405/harness-kit`.

## Branch (feature branch — mandatory)

**Proposed:** `feat/kit-027-s3b-deliverables`, from `master` at `39ad5c3`. Created locally; it also records KIT-WORKFLOW-003A2a PASS (David, 2026-12-19, "yes").

## Decisions (D1–D4 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | Where the manifest lives | A ```deliverables block in the contract (approved with it; changes are amendments) | A separate `DELIVERABLES.md` (one more file, easier to share with the person grading) | Locked (David, 2026-12-19) |
| D2 | Where findings live | `<state>/findings/<ID>.md`, its own file per contract (slice 4 aggregates them) | Extend the evidence file's Findings table (one file, but every past evidence file's table would need the new columns) | Locked (David, 2026-12-19) |
| D3 | When checks 22 and the agent-log rule apply | Only when the manifest lists them, or for audit profiles (`code-audit`, `solidity-audit`, `audit`) for findings; otherwise silent | Always (every contract keeps a register and a log: heavy for small kit changes) | Locked (David, 2026-12-19) |
| D4 | Human-only items | Printed as `HUMAN` lines, never pass, never block; the gate fails only if the agent marks one done | Block PENDING_REVIEW until the human confirms (needs a human-only signal the kit doesn't have until D5) | Locked (David, 2026-12-19) |

## Tests first

### BASELINE
2026-12-19T13:46:18Z: `bash tests/run.sh` at `39ad5c3`: **156/156**, before any gate edit.

### RED (recorded before EXECUTE)
2026-12-19T13:47:21Z: `bash tests/run.sh deliverables` against the unchanged `39ad5c3` gate, exit 1, **3/27 passed**, no SETUP-ERROR. Every check-18, check-22, agent-log and export case lacked its expected line (and fail cases exited 0). The 3 passes are guards already true: `d06-no-manifest-silent`, `f09-not-required-silent`, `k02-suspected-finding-does-not-count` (no F-n counted yet).

### GREEN
2026-12-19T14:00:23Z: `bash tests/run.sh` **183/183** (156 earlier unchanged + 27 new), under `sh`, `dash`, `bash --posix` and a symlinked `TMPDIR`. Evidence: `docs/harness/evidence/KIT-WORKFLOW-003A2b.md`.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures planned (CON-6): **check 18** `all-present`, `missing-threat-model`, `missing-alerts-section`, `threat-model-missing-out-of-scope`, `human-item-shown`, `human-item-marked-done-fails`, `no-manifest-silent`, `work-in-progress-skips`, `v26-skips`; **agent log** `log-ok`, `log-no-rows`, `log-unverified-row`; **export** `export-clean`, `export-with-token-fails` (message has the line, not the token), `export-with-private-key-fails`; **check 22** `register-ok`, `confirmed-without-proof`, `confirmed-with-poc-file`, `open-without-outcome`, `rejected-without-reason`, `accepted-risk-without-residual`, `no-checked-section`, `audit-profile-requires-register`, `not-required-silent`; **check 21 link** `fixed-confirmed-finding-counts`, `suspected-finding-does-not-count`.

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/harness_deliverables.py` | checks 18 and 22, export scan | new |
| `scripts/harness_proof.py` | check 21 reads the findings register | [GROUNDED] |
| `scripts/verify-harness.sh` | checks 18, 22; `HUMAN` lines | [GROUNDED] |
| `tests/fixtures/deliverables/**` | fixtures | new |
| `tests/lib.sh` | manifest, register and log helpers | [GROUNDED] |
| `skills/threat-model/SKILL.md` | threat-model skill | new |
| `skills/threat-model/templates/THREAT_MODEL.md` | template | new |
| `skills/sprint-contract/templates/FINDINGS.md` | findings register template | new |
| `skills/sprint-contract/templates/AGENT_LOG.md` | agent log template | new |
| `skills/sprint-contract/templates/SPRINT_CONTRACT.md` | deliverables block | [GROUNDED] |
| `skills/sprint-contract/SKILL.md` | manifest at intake | [GROUNDED] |
| `skills/erd-authoring/templates/ERD.md` | Intake: deliverables → D-n | [GROUNDED] |
| `skills/harness-review/templates/REVIEW.md` | §0: deliverables, findings | [GROUNDED] |
| `README.md` | deliverables, findings, agent log | [GROUNDED] |
| `FEATURES.json` | A2b status; A2a moved out | [GROUNDED] |
| `FEATURES.archive.json` | A2a PASS | [GROUNDED] |
| `docs/harness/STATE.md` | current contract (bookkeeping) | [GROUNDED] |
| `docs/harness/contracts/KIT-WORKFLOW-003A2b.md` | this contract | new |
| `docs/harness/evidence/KIT-WORKFLOW-003A2b.md` | evidence | new |
| `docs/harness/reviews/KIT-WORKFLOW-003A2b.md` | self-review | new |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#3 | traces: AC-13, R-1 | observable: check 18 passes when every manifest file exists with its sections; a missing THREAT_MODEL.md, a missing README Alerts section and a threat model without Out of scope each fail naming the file and section
AC-2 | slice: ERD-KIT-027#3 | traces: AC-13, CON-7 | observable: a human: item prints HUMAN D-n and is never PASS; evidence marking it Pass fails check 18
AC-3 | slice: ERD-KIT-027#3 | traces: AC-13, R-1 | observable: skills/threat-model/SKILL.md and its template have the seven sections; @threat-model enforces them
AC-4 | slice: ERD-KIT-027#3 | traces: AC-13, R-1, R-9 | observable: check 22 passes a complete register; a confirmed finding without proof, an open finding without an outcome, a rejected or accepted-risk finding without a reason or residual risk, and a missing Checked-nothing-found section each fail; an audit profile requires the register; otherwise check 22 prints nothing
AC-5 | slice: ERD-KIT-027#3 | traces: AC-13, R-1 | observable: check 21 counts F-n as passing evidence only when it is confirmed and fixed
AC-6 | slice: ERD-KIT-027#3 | traces: AC-13, R-8, CON-8 | observable: @agent-log needs at least one row and a Verified by in each; an export: file with a token or private key fails check 18 with the line number and without printing the secret
AC-7 | slice: ERD-KIT-027#3 | traces: AC-13, CON-5 | observable: a pre-2.7 contract skips checks 18 and 22 with the reason; a FAIL-status feature skips them; a contract without a deliverables block prints nothing for them
AC-8 | slice: ERD-KIT-027#3 | traces: AC-13, CON-4, CON-6 | observable: bash tests/run.sh green on Linux and in the fixtures-macos job; ./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove green on the branch
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (fixture and gate results)
- [x] BASELINE before the gate edit; RED before EXECUTE (check 8)
- [x] Portability: macOS `sh` (F7, F11)

## Edge cases / failure modes

- A section heading with extra words ("Alerts (three)"): matched by prefix, case-insensitive.
- A deliverable that is a directory: out of scope; list its key file.
- A finding confirmed by a PoC outside the repo (a video, a gist): cite a file in the repo that links it.
- An export containing an example key from documentation (`AKIA…EXAMPLE`): it fails; the human edits it or replaces it. False positives are safe; false negatives aren't.

## Threat model

The checks show deliverables exist with the right sections, not that their content is good: an empty "Alerts" section passes. The reviewer reads them (REVIEW §0). A finding marked `confirmed` with a proof ID is only as honest as the proof: under `--prove` the proof itself is rerun (slice 3a). The export scan is pattern-based; a secret in an unknown format can slip through, so the human still reads the export before submitting it.

## Blocking questions (gates)

None. Approved with D1–D4 and the branch, 2026-12-19.

## FEATURES.json entry

`KIT-WORKFLOW-003A2b`, verify `bash tests/run.sh deliverables`, FAIL → PENDING_REVIEW by the executor when green. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-19 | 1. A missing `export:` file fails check 18 (fixture x03); a findings Status outside the three values fails check 22 (f10); headings match by prefix (d09) | Edge cases the scope didn't name | executor, recorded for review |
| 2026-12-19 | 2. Check 21 uses the findings register when one exists: `F-n` counts only when confirmed and fixed, and the evidence Findings table no longer counts for F-n in that case. Without a register, the 3a rule stands | Two sources for F-n would let a "fixed here" line in the evidence table outvote a `suspected` row in the register | executor, recorded for review |
