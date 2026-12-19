# EVIDENCE — KIT-WORKFLOW-003A2b

Branch `feat/kit-027-s3b-deliverables` from `master` at `39ad5c3`. Uncommitted until David publishes; gate runs used a scratch commit in a throwaway copy.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh deliverables` → d01–d04, d09 | 0 | `PASS  deliverables (2 files, 10 sections; 1 HUMAN)`; `D-1 THREAT_MODEL.md is missing`; `D-2 README.md has no section 'Alerts'`; `… no section 'Out of scope'`; prefix headings match | 39ad5c3 | 2026-12-19T14:00:23Z | Pass | RED first |
| AC-2 | `bash tests/run.sh deliverables` → d01, d05 | 0 | `HUMAN D-5: add collaborator julien-uneven`, never PASS; evidence marking D-5 Pass → `D-5 is a human step: only a human marks it done` | 39ad5c3 | 2026-12-19T14:00:23Z | Pass | CON-7, D4 |
| AC-3 | read `skills/threat-model/SKILL.md` and `templates/THREAT_MODEL.md`; gate checks 4/5; d01, d04 | 0 | seven sections in both; `@threat-model` enforces them; skill frontmatter valid | 39ad5c3 | 2026-12-19T14:05Z | Pass | |
| AC-4 | `bash tests/run.sh deliverables` → f01–f10 | 0 | complete register passes; confirmed without proof, no outcome, rejected without reason, accepted risk without residual, no Checked section and a bad Status each fail; a PoC file counts as proof; an audit profile requires the register; otherwise silent | 39ad5c3 | 2026-12-19T14:00:23Z | Pass | D2, D3 |
| AC-5 | `bash tests/run.sh deliverables` → k01, k02 | 0 | a claim citing confirmed+fixed F-1 passes; citing suspected F-3 → `cites F-3, which has no passing evidence row` | 39ad5c3 | 2026-12-19T14:00:23Z | Pass | amendment 2 |
| AC-6 | `bash tests/run.sh deliverables` → l01–l03, x01–x03; `VERBOSE=1 … x01 \| grep -c ghp_abc` | 0 · 0 | log needs a step and a Verified by; token → `docs/session-export.md:2 looks like a secret (GitHub token): redact it`; private key named likewise; the token appears 0 times in the output | 39ad5c3 | 2026-12-19T14:00:23Z | Pass | CON-8 |
| AC-7 | `bash tests/run.sh deliverables` → d06–d08, f09 | 0 | pre-2.7 prints SKIP for 18 and 22; FAIL status skips; no deliverables block prints nothing | 39ad5c3 | 2026-12-19T14:00:23Z | Pass | CON-5 |
| AC-8 | `bash tests/run.sh` (sh, dash, `bash --posix`, symlinked TMPDIR); self-test; shellcheck; `./scripts/verify-harness.sh --strict --base origin/master --run-verify --prove` | 0 · 1 · 0 · 0 | 183/183 each; self-test exits 1; shellcheck clean; strict gate green, 0 skipped | 39ad5c3 | 2026-12-19T14:08Z | Pass (local) | **macOS CI job confirms on the PR** |

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-19T13:46:18Z at `39ad5c3`: 156/156.
- **RED** 2026-12-19T13:47:21Z: `bash tests/run.sh deliverables` against the `39ad5c3` gate, exit 1, 3/27 (guards); no SETUP-ERROR.
- **GREEN** 2026-12-19T14:00:23Z: 183/183 (156 + 27); all 27 passed on the first implementation run.

## Changed tests

| Test | Change | Why |
|---|---|---|

## Log

- **Ledger**: KIT-WORKFLOW-003A2a recorded PASS (David, "yes"; merge `39ad5c3`) and archived.
- **`scripts/harness_deliverables.py`** (new): `deliverables` (check 18: manifest parsing with `@threat-model` / `@findings` / `@agent-log` expansion; files and headings by prefix; agent-log steps and Verified by; export scan naming line and kind, never the match; human items as HUMAN lines; fails if the evidence marks a human item done) and `findings` (check 22: register at the manifest's path or `<state>/findings/<ID>.md`; Status, Outcome, Proof, Reason rules; Checked, nothing found). `passing_findings` feeds check 21.
- **`scripts/harness_proof.py`**: check 21 uses the register when it exists (amendment 2).
- **`scripts/verify-harness.sh`**: checks 18 and 22 after 19/21; `HUMAN` lines printed, not counted.
- **Skill** `skills/threat-model/` (SKILL.md + THREAT_MODEL template, seven sections); templates `FINDINGS.md`, `AGENT_LOG.md`; SPRINT_CONTRACT deliverables block; sprint-contract SKILL; ERD template Intake (deliverables → D-n); REVIEW §0 9c; README (section and skills table).
- **Fixtures**: 27 under `tests/fixtures/deliverables/`; helpers `manifest`, `tm_file`, `register`, `agent_log` in `tests/lib.sh`.
- **Note**: the full suite now takes about 9 minutes per shell here; the publish script runs it once.

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|
| F16 | Low | The fixture suite's run time grows with every check (183 cases, each a full gate run) | noted; candidate for slice 8 (run fixtures in parallel, or share one setup per directory) |
| F2 | Medium | Check 1 accepts prose as a runnable `verify` (`known-weak/f2`) | still open |

## Decisions taken in EXECUTE

Amendments 1–2 in the contract.
