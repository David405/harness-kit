# Harness Kit v2.7 — Engineering Requirements Document

**ID:** ERD-KIT-027 · **Profile:** `product-erd` · **Repo:** `David405/harness-kit` (base `0b2c0b7`, v2.6)
**Status:** **APPROVED 2026-12-18** (S2–S4 by David's "Yes", with ONBOARD added and precedence CON-12/13: repo conventions override kit coding defaults unless otherwise stated). Earlier: S0 and S1 locked (from KIT-WORKFLOW-003 v0.2, approved by David 2026-12-18, "proceed": D1–D9 defaults). **S2, S3 and S4 drafted; each needs David's gate.**
**Planning/research input:** `KIT-WORKFLOW-003.md` v0.2 (readiness review, gaps G1–G12, Relay intake dry run, daily-review design, not-fixing list).
**Architecture:** §6 of this file. It's small enough not to need a separate `architecture.md`; recorded as a divergence in §5.

> **Stage note.** The kit says never run ERD stages together. That rule exists so decisions are locked before prose is written. Here S1 was locked *before* this document existed (D1–D9 in KIT-WORKFLOW-003), so S2–S4 are presented together for review. David can still reject any one of them; nothing is built until all three gates pass.

---

## Executive Summary

Kit v2.6 tells agents what to do, but too much of it is still trusted rather than checked. Contracts are local, so CI can't see them. Evidence is prose. Review is self-review. Nothing reruns a fix's test against the original code. The kit's own gate script has no tests.

v2.7 makes the **flow** the product:

**ONBOARD (brownfield, once per repo) → PLAN/RESEARCH (intake) → ERD (constraints, rules, features) → SPRINT CONTRACT per slice → TDD EXECUTE → PROVE → VERIFY → INDEPENDENT REVIEW → PENDING_REVIEW → HUMAN PASS/MERGE → DAILY REVIEW → new slices.**

Every artifact carries IDs, so a chain runs unbroken from a quoted requirement to a passing, rerunnable check: **R → CON/AC → slice → contract AC → proof test → evidence row → review record → PASS.** An agent that strays breaks the chain, and a gate check fails.

## Intake

Quoted verbatim from David's messages (chat, 17–18 Dec 2026). Paraphrase lives in the rest of this ERD.

| R-n | Source | Quote | Type | Explicit/Implied |
| --- | --- | --- | --- | --- |
| R-1 | David, 18 Dec 06:04 | "the goal of the harness-kit is to take away the freedom of the agents to hallucinate or stray away from the goal of the task while delivering the highest standard/quality of work and proof the work that has been done" | non-functional | explicit |
| R-2 | David, 18 Dec 06:04 | "these changes should go into the harness-kit first before any it is onboarded or installed on any product" | constraint | explicit |
| R-3 | David, 18 Dec 06:13 | "the flow for building is planning/research -> generates an erd with contstraints/rules/features -> sprint contract for a slice" | functional | explicit |
| R-4 | David, 18 Dec 06:25 | "onboarding should include the agent learning the architecture, structure, constraint, best practices and rules of a project/repo and these should override the harness' own coding philosophies" … "unless otherwise states" | functional | explicit |
| R-5 | David, 18 Dec 05:55 | "recommend a practical way to automate daily code reviews so the agent does not repeat old findings or create duplicate reports" | functional | explicit |
| R-6 | David, 17 Dec | "all tests in done in a separate folder for the actual code, supports unit, e2e and integration tests but not too many test cases that a human cannot review or follow up" | functional | explicit |
| R-7 | David, 17 Dec | "the tests should use fakes and real datasource where necessary" | functional | explicit |
| R-8 | David, standing instruction | "always write a detailed log of changes and their verification after eac work" | deliverable | explicit |
| R-9 | David, 18 Dec 05:55 | "Keep tasks, decisions, findings, verification results, and remaining work current and traceable across sessions." | non-functional | explicit |

### Ambiguity log

| # | Ambiguity | Default assumption | Cost if wrong |
| --- | --- | --- | --- |
| 1 | Interview assignment (Relay) not received | Plan the kit without it; run it through intake when it arrives | Medium: kit features it needs may be missing (mitigated by the §5.2 dry run in KIT-WORKFLOW-003) |

## Goals and Non-Goals

### Goals
- **G-1** The flow above is the kit's single spine. Every build contract traces to an ERD slice; every slice to quoted requirements.
- **G-2** Every claim of done, fixed or verified can be rerun by someone other than the author, from the repo alone.
- **G-3** Ways an agent strays (invents, over-scopes, weakens tests, breaks APIs, skips deliverables, grades itself) each fail a named gate check.
- **G-4** State survives sessions and machines: a fresh session resumes from the repo.
- **G-5** The kit proves itself: every gate check has a passing and a failing fixture test, run in kit CI.
- **G-6** Daily review that never repeats a finding and remembers what was dismissed or fixed.

### Non-Goals (restated from KIT-WORKFLOW-003 §13, not summarised)
- **NG-1** No model-based hallucination detector. Remove the opportunity, don't police the prose.
- **NG-2** No thresholds (coverage, complexity) shipped by the kit.
- **NG-3** Agents never set PASS, merge, deploy or change permissions.
- **NG-4** Daily review is advisory, not a merge blocker.
- **NG-5** No raw transcripts committed; exports only after redaction, only when a deliverable asks.
- **NG-6** No agent runtime or orchestrator of our own; the kit stays tool-agnostic.
- **NG-7** No product onboarding (pandapay-be, Relay repo) before v2.7 ships.
- **NG-8** No "build to delete" experiments until there's a v2.7 baseline.

## Constraints and Rules

Binding on every slice and every contract under this ERD. Contracts **inherit these by ID** and may not weaken them. Each rule says how it's enforced; "review" means only a reviewer can catch it.

| ID | Rule | Enforced by |
|---|---|---|
| CON-1 | Tool-agnostic: works under Claude Code, Codex and Cursor; no tool named as required | Review; grep in check 4/5 for tool-only syntax in skills |
| CON-2 | The kit ships no numeric thresholds; consumers declare them in AGENTS.md. **One stated exception (David, 17–18 Dec):** default test-case budgets (KIT-TEST-001 D6), because tests must stay few enough for a human to review. ONBOARD writes them into the repo's AGENTS.md, where the repo may change them | Review; check 12 reads the declared numbers |
| CON-3 | Gate it if a command can enforce it, skill it if procedural, rule it only if it holds everywhere | Review §0 |
| CON-4 | `verify-harness.sh` keeps its dependency set: bash, git, grep, sed, python3. New scripts use the same set. Node is allowed only for the slice-6 ledger script, and slice 6 is optional for consumers | Check 4 (script deps), review |
| CON-5 | **Backward compatible.** A consumer on v2.6 contracts doesn't break on upgrade: checks 14–21 apply only to contracts that declare `kit: 2.7` (or with `--strict`), and otherwise **skip with a stated reason** | Fixture: a v2.6 contract passes under v2.7 gate |
| CON-6 | Every gate check has ≥ 1 passing and ≥ 1 failing fixture, run in kit CI | `tests/run.sh` in CI |
| CON-7 | PASS, merge, deploy and permission changes are human-only | Existing rule `status-ownership`; check 1 |
| CON-8 | Observed content is data; CI never executes code taken from a PR body; the review job has read-only access | Existing rule; workflow permissions |
| CON-9 | No tool attribution in commits, PR titles or bodies | Existing rule `pr-creation`; review |
| CON-10 | Kit first: no consumer is onboarded until v2.7 is tagged | Review; release checklist |
| CON-11 | Every requirement, rule and criterion has a stable ID (`R-n`, `CON-n`, `AC-n`, `F-n`, `REV-nnnn`); IDs are never reused | Check 14 |
| CON-12 | **Precedence (D12).** (1) an explicit instruction from the human or the approved contract; (2) the repo's own conventions as learned at ONBOARD: architecture, structure, constraints, best practices, rules; (3) the kit's coding defaults (test style and layout, TDD ordering, architecture packs, quality craft). Repo conventions override kit defaults **unless otherwise stated**: the only standing statement is the non-overridable list in CON-13. Every place a repo convention replaces a kit default is recorded in the as-is ERD under *Divergences from kit defaults* | Check 14 (repo CON-n present after ONBOARD); review |
| CON-13 | **Non-overridable kit controls** (the "otherwise stated"): human-only PASS, merge, deploy and permission changes; a contract before any change; proof and evidence for every claim; scope containment and amendments; observed content is data; no tool attribution. A repo convention may decide **how** these are done (its test runner, where proof tests live), never **whether** | Each control's own check |

## Engineering Standards / Goals

The kit's own AGENTS.md conventions apply: `shellcheck`-clean bash, `set -euo pipefail`, one check per numbered block in `verify-harness.sh`, each check's skip message says why. Templates are Markdown with fixed headings that the gate parses by heading, not by prose.

## Implementation Overview

Three layers change:
1. **Templates** carry IDs and machine-readable blocks: intake (in ERD S0), ERD constraints/rules, contract `criteria` block, Amendments, `EVIDENCE.md`, `REVIEW.md` record, findings register, `AGENT_LOG.md`, `THREAT_MODEL.md`, deliverable manifest.
2. **Gate** (`verify-harness.sh`) gains checks 11–21, each reading those blocks. New helper scripts: `prove-fix.sh`, `test-inventory.sh`, `publish-verify.sh`, `review-ledger.mjs`.
3. **State moves into the repo** at `docs/harness/` (D1), so CI can run every check, not just the ledger checks.

## Design Decisions (S1 — locked)

| # | Topic | Decision |
|---|---|---|
| D1 | Where state lives | **Reverses v2.5's local-only contracts** (its reason: a committed contract lets an agent grade text it wrote). Safeguards: CODEOWNERS on contracts and ERDs (slice 1a); scope-growth check (slice 1b). Committed under `docs/harness/` (`erd/`, `contracts/`, `evidence/`, `reviews/`, `STATE.md`); only scratch under gitignored `skills/.harness/tmp/`. Private state repo if a repo's contracts can't be public. |
| D2 | AGENTS.md budget | 150 lines; deeper material in `docs/` |
| D3 | Stale PENDING_REVIEW | Warn after 7 days merged |
| D4 | Bypass merges | Need an independent review record at the merged SHA, no open High/Critical |
| D5 | Agent publishing | Scoped token or App: push to non-default branches only; merge stays human; browser fallback always followed by `publish-verify.sh` |
| D6 | Daily review runner | GitHub Actions cron + `claude-code-action`, shadow mode first |
| D7 | Independent reviewer | Fresh Claude session/subagent; Codex as second reviewer for money/auth paths |
| D8 | Relay deadline before v2.7 | Ship `v2.7-rc` after slices 1a–3 **and 7 (ONBOARD)**; 4–6 follow in v2.7 |
| D9 | Session exports | Only after redaction, only when a deliverable asks |
| D10 *(new, follows from the flow)* | Is the ERD optional? | **No, for building.** Every build contract cites an ERD slice. Work inside an existing ERD adds a slice by **ERD amendment** (one row plus its FEATURES entry, human-approved) instead of skipping the ERD. Only `hotfix` (with a retro contract), `ops-docs` and audit profiles are exempt. |
| D12 *(new, David 18 Dec)* | Who wins when the repo and the kit disagree? | The repo, unless otherwise stated (CON-12, CON-13). The agent learns the repo's conventions at ONBOARD and applies them over the kit's coding philosophies. |
| D13 *(new)* | How does a brownfield repo enter the flow? | A gated **ONBOARD** stage before planning, run once per repo (slice 4). It produces an **as-is ERD**, so D10 never blocks a brownfield repo: new work adds slices to it by amendment. |
| D11 *(new)* | Where intake lives | Inside `erd-authoring` **S0 Frame**, not a separate skill: research feeds the ERD, and the kit already forbids running research and ERD as parallel stages. |

### Acceptance Criteria / Done Signals

The release is done when every AC below passes with an evidence row. Each traces to a goal and to the KIT-WORKFLOW-003 criterion it implements.

| AC | Done signal | Goal | From | Traces |
|---|---|---|---|---|
| AC-1 | ERD S0 has an intake section: quoted requirements `R-n`, rubric mapping, ambiguity log, `BLOCKED: missing input` stop rule | G-1 | AC-P1, P2 | R-3 |
| AC-2 | ERD has a **Constraints and Rules** section with `CON-n`, each naming how it is enforced | G-1, G-3 | new | R-1, R-3 |
| AC-3 | Check 14: contract AC → ERD slice → R/CON, no orphans either way; a build contract without a slice fails (D10) | G-1, G-3 | AC-P3, C1 | R-1, R-3 |
| AC-4 | Contract `criteria` block parses; Amendments table; check 7 accepts an out-of-map file only with an amendment | G-3 | AC-C1, C2 | R-1 |
| AC-5 | `EVIDENCE.md` one row per AC; check 15 blocks PENDING_REVIEW on a missing or failing row | G-2 | AC-V1, V2, V3 | R-1, R-8 |
| AC-6 | PASS needs `passedAt`, `mergeSha`, `reviewRef` (check 1); stale PENDING_REVIEW warning (check 16) | G-2, G-4 | AC-T1, T2 | R-9 |
| AC-7 | State under `docs/harness/`; resume drill passes from a fresh clone | G-4 | AC-C3, T3 | R-9 |
| AC-8 | Size budget check 17 (AGENTS.md lines; ledger split into active and archive) | G-4 | AC-T4 | R-9 |
| AC-9 | Kit's own FEATURES `verify` fields are runnable commands; `tests/run.sh` runs every check's fixtures in CI | G-5 | new (kit finding) | R-1 |
| AC-10 | Test-plan skill and checks 11–13 (KIT-TEST-001) | G-3 | KIT-TEST-001 | R-6, R-7 |
| AC-11 | `prove-fix.sh`: proof tests fail on an assertion at base, pass at head | G-2, G-3 | AC-V4 | R-1 |
| AC-12 | Checks 19 (changed tests), 20 (additive API), 21 (claims cite evidence) | G-3 | AC-V5–V7 | R-1 |
| AC-13 | Check 18 deliverable manifest; threat-model skill; findings register; `AGENT_LOG.md` | G-2, G-3 | AC-P4, P5, R5, T5 | R-1 |
| AC-14 | Fresh-context review, REVIEW record, bypass rule, shared findings ledger | G-3 | AC-R1–R4 | R-1 |
| AC-15 | `publish-verify.sh` catches an orphan branch and a blob mismatch | G-2 | AC-I1, I2 | R-1 |
| AC-16 | Daily review: AC-D1–D6 pass on the seeded fixture repo, duplicate ≤ 5%, useful ≥ 50%, all planted Highs found | G-6 | AC-D1–D6 | R-5 |
| AC-17 | v2.6 consumer contract still passes the v2.7 gate (CON-5) | — | new | R-2 |
| AC-19 | ONBOARD O1–O6 on a fixture brownfield repo: detected commands run green; baseline test inventory recorded; as-is ERD lists the repo's architecture, structure and rules as CON-n with source quotes; ledger triaged; pre-existing findings fingerprinted; gate moves from report-only to blocking only on approval | G-1, G-4 | new (D13) | R-4 |
| AC-20 | Precedence: on a fixture whose repo declares its own test layout and style, the kit's defaults (e.g. KIT-TEST-001 layout check 11) defer to the repo and the divergence is recorded; a repo rule that tries to drop a CON-13 control is refused with the control named | G-3 | new (D12) | R-4 |
| AC-18 | End-to-end dry run: a fixture "assignment" goes through the whole flow, and every gate check runs and passes | G-1–G-5 | new | R-2, R-3 |

## API / Data Contracts (S3)

**Contract `criteria` block** (parsed by checks 14, 15):

````markdown
```criteria
AC-1 | slice: ERD-KIT-027#1 | traces: R-3, CON-5 | observable: check 14 exits 1 on fixtures/trace/orphan-r
```
````

**`EVIDENCE.md` row** (parsed by checks 15, 21): `| AC-n | command | exit | key counts | sha | utc | Pass/Fail/Waived | note |`

**Findings register row:** `| F-n | severity | location | status: confirmed/suspected/rejected | proof test | outcome: fixed/not-fixed/accepted-risk | reason |`

**Ledger PASS fields:** `passedAt` (ISO), `mergeSha` (40 hex), `reviewRef` (path to `docs/harness/reviews/…`).

**Gate exit codes** stay as today: 0 pass, 1 violation, 2 usage error. Each skipped check prints `SKIP <n>: <reason>`.

## Risks, Security Concerns, and Pre-Mortem

| Risk | Mitigation |
|---|---|
| Ceremony grows until nobody follows it | Size budgets; every artifact must be consumed by a check; G11 deletion experiments after release |
| Gate parsing is brittle (prose drift) | Parse fixed headings and fenced blocks only; fixtures for malformed input |
| Committed contracts leak sensitive detail | D1 private-state-repo option; no secrets in contracts, which `security-checklist` already covers |
| Agents game the checks (e.g. trivial proof tests) | Proof must fail **on an assertion at base**; independent review reads proof tests; daily review |
| Upgrading breaks consumers | CON-5 opt-in by contract version; AC-17 |
| Daily review becomes noise | Shadow mode on fixtures; advisory only (NG-4); measured thresholds before turning on |

**Pre-mortem: "v2.7 shipped and agents still strayed."** Likely causes: a check that skips silently (CON-5 skip reasons must print), contracts not committed in a consumer (onboarding checks `docs/harness/` exists), human bypassing review (D4 record required).

## Open Questions

| Question | Owner | Needed by |
|---|---|---|
| Relay item 1, code repo, deadline | David | Before slice 3 is scheduled (D8) |
| Rule `no-stage-harness-files` and `.gitignore` forbid committing contracts; D1 reverses that | Resolved by slice 1a (rule amended, legacy path still read) | Slice 1a |
| Private state repo needed for pandapay-be? | David | Before HARNESS-MIGRATE-001 |

## Implementation plan: Feature slices (S4)

Order follows dependencies: **1a → 1b → 2 (KIT-TEST-001) → 1c → 3 → …**. Every slice is a working behaviour with a functional test on a fixture repo inside the kit.

| Slice | Working behaviour | Functional test | Notes |
| --- | --- | --- | --- |
| 1a | **The gate is under test, and state can be committed.** Characterization fixtures pin checks 1–10 as they behave today; kit CI runs them; the gate reads state from committed `docs/harness/` and still from legacy `skills/.harness/`; with committed state, checks 6–8 run in CI instead of skipping | `tests/run.sh`: every check 1–10 has a pass and a fail fixture, green against the **unmodified** gate first; `docs-harness-ci` fixture runs check 7 with no local state; `v26-layout` fixture passes unchanged | AC-7, AC-9 (runner), AC-17. Contract: `KIT-WORKFLOW-003A1a`. Must land before any other gate change |
| 1b | **Requirements trace to slices and contracts.** Intake in ERD S0; Constraints and Rules (`CON-n`); contract `criteria` block citing a slice; Amendments; check 14 (traceability, D10); **scope-growth check: a contract whose impact map grows in a PR (base vs head) fails without a matching amendment** (D1-R safeguard b) | Fixtures `trace-ok` passes; `orphan-r`, `orphan-ac`, `no-slice`, `out-of-map-no-amendment`, `impact-map-grew-without-amendment` each fail on the expected check | AC-1–4. `KIT-WORKFLOW-003A1b` |
| 2 | **Test plans an agent can't inflate.** Test-plan skill; layout, traceability/budget and no-`.only`/skip checks; test inventory | Fixtures for checks 11–13 pass and fail; `test-inventory.sh` lists names deterministically | AC-10. Contract: `KIT-TEST-001` v0.3. **Runs after 1b, before 1c** (David, 18 Dec): check 12 needs 1b's AC IDs; repo layout and budget overrides per CON-12 |
| 1c | **Done means proven.** `EVIDENCE.md`; check 15 (evidence per AC), PASS fields in check 1, check 16 (stale PENDING_REVIEW), check 17 (size budget); kit's own open FEATURES `verify` fields runnable | `missing-evidence`, `failing-evidence`, `pass-without-sha`, `stale-pending`, `agents-too-long` each fail; complete fixture passes | AC-5, 6, 8, 9 (ledger). `KIT-WORKFLOW-003A1c` |
| 3 | **Fixes that prove themselves.** proof base/head, changed-test register, additive API, claims lint, deliverable manifest, threat model, findings register, agent log | Fixture "vulnerable service": real exploit test fails at base, passes at head; a fake proof (fails on import) is rejected; silently deleted test, renamed endpoint, unsupported README claim and missing THREAT_MODEL each fail | AC-11–13. Contract: `KIT-WORKFLOW-003A2`. rc moves to after slice 7 (ONBOARD) |
| 4 | **Review by someone who didn't build it.** Fresh-context review skill, REVIEW record, bypass rule, findings ledger shared with daily review | Fixture: PENDING_REVIEW without a review record fails; a bypass-merge fixture without a record fails | AC-14. `KIT-WORKFLOW-003B` |
| 5 | **Publishing that can't silently go wrong.** `publish-verify.sh` | Fixture: orphan branch fails; mismatched blob fails; good branch passes | AC-15. `KIT-WORKFLOW-003C` |
| 6 | **Daily review that never repeats itself.** Reads the pre-existing fingerprints recorded at ONBOARD O5, so historical debt is never reported as new. Ledger script, skill, workflow template | Seeded fixture repo, 5 scripted days: AC-D1–D6 | AC-16. `KIT-WORKFLOW-003D` |
| 7 | **Onboard a brownfield repo (ONBOARD O1–O6).** The agent learns the repo first: detect stack and real commands; record a test baseline; harvest architecture, structure, constraints, best practices and rules from code and existing docs (AGENTS.md, CLAUDE.md, ADRs, lint configs, CI) into an **as-is ERD** with CON-n and source quotes; triage the existing ledger; fingerprint pre-existing findings; turn the gate from report-only to blocking. Each step gated by the human. Replaces `harness-onboard` step 5 (gitignore state) per D1 | Fixture brownfield repo with its own layout, lint rules and a stuck ledger: AC-19 and AC-20 | AC-19, 20. `KIT-ONBOARD-027`. Needs slices 1b, 1c, 2, 3. **`v2.7-rc` after this slice (D8)**: the Relay take-home is existing code, so it's a brownfield onboarding too |
| 8 | **Release v2.7.** End-to-end dry run, README, version bump, CHANGELOG, tag | AC-18: fixture assignment through the whole flow, every check runs and passes | Human tags the release |

### FEATURES.json seed

```json
[
  {"id":"KIT-WORKFLOW-003A1a","name":"Gate under characterization tests; committed docs/harness state with legacy fallback","priority":1,"verify":"bash tests/run.sh && ./scripts/verify-harness.sh","status":"FAIL","notes":"From ERD-KIT-027 slice 1a"},
  {"id":"KIT-WORKFLOW-003A1b","name":"Intake in ERD S0, CON-n rules, criteria block, amendments, check 14","priority":2,"verify":"bash tests/run.sh trace","status":"FAIL","notes":"From ERD-KIT-027 slice 1b"},
  {"id":"KIT-WORKFLOW-003A1c","name":"EVIDENCE.md and checks 15-17; PASS evidence fields","priority":4,"verify":"bash tests/run.sh evidence","status":"FAIL","notes":"From ERD-KIT-027 slice 1c"},
  {"id":"KIT-TEST-001","name":"Test-plan skill and checks 11-13","priority":3,"verify":"bash tests/run.sh testplan","status":"FAIL","notes":"From ERD-KIT-027 slice 2"},
  {"id":"KIT-WORKFLOW-003A2","name":"Proof controls: prove-fix, changed tests, additive API, claims, manifest, threat model, findings, agent log","priority":5,"verify":"bash tests/run.sh proof","status":"FAIL","notes":"From ERD-KIT-027 slice 3; v2.7-rc after this"},
  {"id":"KIT-WORKFLOW-003B","name":"Independent review record and bypass rule","priority":6,"verify":"bash tests/run.sh review","status":"FAIL","notes":"From ERD-KIT-027 slice 4"},
  {"id":"KIT-WORKFLOW-003C","name":"publish-verify.sh","priority":7,"verify":"bash tests/run.sh publish","status":"FAIL","notes":"From ERD-KIT-027 slice 5"},
  {"id":"KIT-WORKFLOW-003D","name":"Daily review with fingerprint dedupe","priority":8,"verify":"bash tests/run.sh daily-review","status":"FAIL","notes":"From ERD-KIT-027 slice 6"},
  {"id":"KIT-ONBOARD-027","name":"Brownfield ONBOARD O1-O6: learn repo conventions into an as-is ERD; precedence over kit defaults","priority":9,"verify":"bash tests/run.sh onboard","status":"FAIL","notes":"From ERD-KIT-027 slice 7; v2.7-rc after this"},
  {"id":"KIT-RELEASE-027","name":"v2.7 end-to-end dry run and release","priority":10,"verify":"bash tests/run.sh e2e","status":"FAIL","notes":"From ERD-KIT-027 slice 7; tag is human"}
]
```

## Appendices

### Divergences
- No separate `architecture.md` (§6 below is short enough). Recorded here per the erd-authoring rule "never diverge silently".
- S2–S4 presented together; see the stage note at the top.

## 6. Architecture (S2)

```
 brief / PRD / rubric
        │  quoted, numbered (R-n)                        ┌──────────── docs/harness/ (committed) ───────────┐
        ▼                                                │ erd/ERD-*.md   contracts/*.md   evidence/*.md    │
  ERD  S0 intake → S1 decisions → S2 design → S3 CON/AC → S4 slices + FEATURES seed                         │
        │                                                │ reviews/*.md   findings ledger   STATE.md         │
        ▼  one per slice (cites slice; inherits CON/AC)  └──────────────────────────────────────────────────┘
  SPRINT CONTRACT ──amendments──▶ EXECUTE (TDD) ──▶ PROVE (base red / head green) ──▶ VERIFY (EVIDENCE rows)
        │                                                                              │
        ▼                                                                              ▼
  verify-harness.sh  checks 1–21  ◀── runs locally and in CI (state is committed, so nothing skips) ──┘
        │
        ▼
  INDEPENDENT REVIEW (fresh context) → REVIEW record → PENDING_REVIEW → HUMAN PASS (mergeSha, reviewRef) → merge
        │
        ▼
  DAILY REVIEW (fingerprinted ledger) → new findings → accepted ones become ERD amendments / new slices
```

**Boundaries:** the agent writes intake, ERD drafts, contracts, code, tests and evidence. The gate and CI decide pass/fail. The independent reviewer writes review records. The human approves ERD gates and contracts, confirms branches, sets PASS, merges and tags.

**Data ownership:** the ledger (`FEATURES.json`) owns status; `docs/harness/` owns the reasoning and proof; git owns history. Nothing that a check needs lives outside the repo.
