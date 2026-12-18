# KIT-WORKFLOW-003 — Workflow readiness review and fixes (state, evidence, independent review, daily review)

**Status:** APPROVED v0.3, 2026-12-18 (David: "proceed" = D1–D9 at their defaults). This is now the **planning/research record**; the build plan lives in ERD-KIT-027 (slices, constraints, ACs) and per-slice sprint contracts. Superseded here: §4 slice tags and §8 ordering. v0.2 makes the kit release the gate for any product onboarding, adds the proof controls the Relay brief demands (§5.2, AC-P4/P5, AC-V4–V7, AC-T5, AC-R5), and lists what is not being fixed (§13).

**Purpose of the kit (David, 18 Dec):** take away the agent's freedom to hallucinate or stray from the task, while delivering the highest standard of work **and proof of the work done**. Every control below is judged against that sentence. A control that doesn't remove a way to stray, raise quality, or produce proof doesn't belong in the kit.

**Kit first:** all of this lands and ships in harness-kit (v2.7) **before** the kit is onboarded or installed on any product, including pandapay-be and the Relay take-home repo. Validation uses fixture repos inside the kit, not a product.
**Repo:** `David405/harness-kit` (kit at v2.6, `0b2c0b7`). Consumer evidence from `Afropanda-Esports/pandapay-be` (main `e9733df`).
**Profile:** `ops-docs` for slices A1, B and C (process, templates, gate script). Slice A2 ships scripts with fixture tests (`prove-fix.sh`, checks 18–21), so it is `service`. Slice D ships a script with tests, so it is `service`.
**Blocks:** KIT-TEST-001 (see §7).

## 0. Why this exists, and what it replaces

David asked for the interview assignment to be turned into acceptance criteria, then the workflow made ready to deliver it at a 99% quality target. **There is no assignment yet.** The only candidate is the Relay take-home, and as of 16 Dec it had not arrived. Nothing in the pandapay-be folder, this chat or past chats contains a brief or rubric. David then redirected: improve the harness against current best practice.

So the "assignment" for this contract is the six workflow phases David named (planning, sprint contract, implementation, verification, review, tracking/state) plus a daily-review automation. §4 states them as numbered acceptance criteria. When a real assignment arrives, §5.1 (intake) is how it gets translated, and nothing else in this contract has to change.

**Update (v0.2):** David then pasted part of the Relay brief (items 2–4, Rules, Evaluation criteria, Non-goals, Submission). Item 1, the brief's opening and the code to be secured are still missing. §5.2 runs that excerpt through intake as the worked example. Each thing the brief asks a candidate to *prove* became a kit requirement, because a kit that can't produce that proof can't take on this assignment.

**How quality is measured here (the "99%").** A percentage needs a denominator. Here it is the **share of acceptance criteria in §4 that pass with recorded evidence**, plus **zero open High/Critical findings from an independent review**. 99% of 24 criteria is not a meaningful bar, because one miss is 96%. So the real bar is: **all ACs pass, or each miss is named, with a reason, in the PR.** For an external assignment, the denominator becomes its rubric lines (see §5.1).

## 1. Sources inspected

| Source | What was read |
|---|---|
| harness-kit `0b2c0b7` | README, `AGENT_PROCESS.md`, `STATE.md` template, `SPRINT_CONTRACT.md` headings, all 9 `SKILL.md`, `REVIEW.md` §0, `verify-harness.sh` checks 1–10, kit `FEATURES.json` |
| pandapay-be (Mac, `e9733df`) | `AGENTS.md` (464 lines), `FEATURES.json` (313 KB, 208 features), `skills/.harness/` (6 contracts, 7 logs, **no STATE.md**), `.github/workflows/*` |
| This session | TEST-001A and PARTNER-001A end to end: contract, RED/GREEN, publish via browser upload, orphan-branch incident, 4 merges by review bypass |
| External practice | Anthropic, *Effective harnesses for long-running agents* (Nov 2025); Anthropic, *Harness design for long-running application development* (Mar 2026); OpenAI, *Harness engineering* (Feb 2026); GitHub docs, SARIF `partialFingerprints` for alert de-duplication |

## 2. What current practice says (only the parts that change something here)

1. **State lives in versioned artifacts, not in memory or chat.** Anthropic's long-running harness gives every session the same artifacts: a JSON feature list, a progress file, git history and an init script. Each session starts by reading them. *Kit status: has the ledger, the STATE.md template and the BOOT step. pandapay-be has no STATE.md, and contracts and logs are gitignored on one laptop.*
2. **Plans and decision logs are checked into the repo.** OpenAI keeps active and completed execution plans plus a tech-debt tracker in `docs/exec-plans/`, versioned next to the code, "so agents don't depend on external context". *Kit status: contracts are deliberately gitignored. That is the biggest conflict with current practice, and D1 decides it.*
3. **The entry file is a map, not an encyclopedia.** OpenAI's AGENTS.md is about 100 lines and points to deeper docs. CI checks that the knowledge base is current and cross-linked, and a recurring "doc-gardening" agent opens fix-up PRs. *pandapay-be: AGENTS.md is 464 lines; FEATURES.json is 313 KB and cannot be read in one pass, yet BOOT says to read it.*
4. **A separate evaluator, negotiated contracts, hard thresholds.** In Anthropic's three-agent design, generator and evaluator agree a sprint contract before work starts. The evaluator grades against criteria with hard thresholds, and is far easier to tune toward skepticism than a generator is to make self-critical. Agents reviewing their own work tend to approve it. *Kit status: the same agent executes and runs `harness-review`. Today four PRs merged by review bypass with no other reviewer.*
5. **Build to delete.** Anthropic removed sprints and per-sprint evaluation once the model no longer needed them. The kit already says this ("Build to delete"); it has never been exercised (§5.8).
6. **Findings de-duplicate by fingerprint, not by line.** GitHub code scanning matches results across runs with SARIF `partialFingerprints`, and warns that inconsistent file paths produce a new alert each run. That is the model for §6.

## 3. Readiness by phase

Scale: **Ready** (works and is enforced) · **Partly** (designed, but not enforced or not used) · **Not ready** (missing, or failing in practice).

| Phase | Kit (design) | pandapay-be (in use) | Verdict | Main evidence |
|---|---|---|---|---|
| 1 Planning | ERD + slice research; depth matrix | Contracts only | **Partly** | No intake step that turns an external brief or rubric into requirement IDs, an ambiguity log and a "missing input → stop" rule. Today's request hit exactly this gap. |
| 2 Sprint contract | Strong template: scope, impact map, falsifiable criteria, Decisions, branch | Used well (TEST-001, PARTNER-001) | **Partly** | Criteria have no IDs, so evidence can't point at them. No amendment log: TEST-001A dropped A4 and the record is in a log, not the contract. Contracts sit on one laptop; KIT-TEST-001 lives in an expiring cloud folder. |
| 3 Implementation | TDD/RED rules; impact-map containment (check 7) | RED recorded by hand; no gate | **Partly** | Containment and RED are never machine-checked in pandapay-be, because it runs process v1.1 with no `verify-harness.sh`. Publishing is manual browser upload; today it created an orphan branch that only blob-ID checks caught. |
| 4 Verification | Gate checks 1–10, run again in CI | CI runs lint/test/build/e2e only | **Partly** | Evidence is prose in `logs/*.md`, not mapped per criterion. Counts and test-name diffs were done ad hoc this session; nothing requires them. |
| 5 Review | `harness-review` §0 contract compliance | Same agent reviews own work | **Not ready** | No independent reviewer, no findings ledger, no de-duplication. #248, #249, #52 and #53 merged on 18 Dec by bypass with zero reviews. |
| 6 Tracking/state | Ledger + STATE.md + check 10 (stale inbox) | **155 of 208** features stuck at PENDING_REVIEW; AGENTS.md says "10"; no STATE.md | **Not ready** | The ledger no longer says what is done. The cloud agent cannot read the contracts or logs it needs to resume. |

## 4. Acceptance criteria for this contract

Each criterion has an ID, an observable and the evidence that proves it. Slice in brackets.

**Planning**
- **AC-P1 [A1]** `skills/intake/` exists with `REQUIREMENTS.md`: each requirement has an ID, a verbatim source quote, a type (functional / non-functional / deliverable / constraint), linked ACs, and a rubric line where a rubric exists. *Evidence:* fixture brief → filled template in `tests/fixtures/intake/`.
- **AC-P2 [A1]** Intake has an **ambiguity log** and a **stop rule**: if the brief, rubric or a named input is missing, the agent records it and stops before any contract. *Evidence:* the fixture with a missing rubric produces a `BLOCKED: missing input` line and no contract.
- **AC-P3 [A1]** `SPRINT_CONTRACT.md` cites requirement IDs, so every AC traces back to a requirement and every requirement forward to at least one AC. *Evidence:* the new gate check 14 fails on an orphan in either direction.
- **AC-P4 [A2]** **Deliverable manifest:** intake lists every required deliverable (file, the sections it must contain, and any human-only step such as "add collaborator `julien-uneven`"). Gate check 18 verifies each file exists and each required heading is present; human-only steps show as `HUMAN` and are never marked done by the agent. *Evidence:* fixture: a missing `THREAT_MODEL.md` or a missing "three alerts" section fails.
- **AC-P5 [A2]** `skills/threat-model/` with `THREAT_MODEL.md`: assets, actors, trust boundaries, entry points, threats (STRIDE per boundary), the mitigation or finding ID for each, residual risk, and an explicit out-of-scope section where deliberately unbuilt controls (e.g. authentication) are still discussed. *Evidence:* template plus a filled fixture; check 18 enforces its sections when the manifest lists it.

**Sprint contract**
- **AC-C1 [A1]** Success criteria use IDs (`AC-<n>`) inside a fenced `criteria` block that a script can parse. *Evidence:* check 14 parses the fixture contract.
- **AC-C2 [A1]** The contract has an **Amendments** table (date, change, reason, approved by). Check 7 accepts a file outside the impact map only when an amendment names it. *Evidence:* fixture: out-of-map file fails without an amendment and passes with one.
- **AC-C3 [A1]** Contracts, evidence and STATE live where D1 decides, reachable from a fresh session on another machine. *Evidence:* resume drill, AC-T3.

**Implementation**
- **AC-I1 [C]** `scripts/publish-verify.sh <base> <branch>` compares a pushed branch's changed-file blob IDs with the local commit and confirms the branch's merge-base is the expected base. This would have caught today's orphan branch. *Evidence:* fixture repo: an orphan branch fails, and a matching branch passes.
- **AC-I2 [C]** The publish path is decided (D5), so routine branch pushes stop depending on browser uploads. *Evidence:* one real PR published by the chosen path, with `publish-verify.sh` green.

**Verification**
- **AC-V1 [A1]** Each contract has an `EVIDENCE.md`, one row per AC: command or check, exit code, key counts, commit SHA, timestamp, and Pass / Fail / Waived (with reason). *Evidence:* template plus a filled fixture.
- **AC-V2 [A1]** Gate check 15: a feature may be PENDING_REVIEW only if every AC has an evidence row, and none says Fail. *Evidence:* fixture with a missing row fails.
- **AC-V3 [A1]** David's standing "detailed log after each piece of work" becomes the kit's `EVIDENCE.md` plus a short narrative section, so there is one artifact instead of two. *Evidence:* `logs/` no longer required; README says so.
- **AC-V4 [A2]** **Proof on the original code.** For each fix, the contract names its proof test(s). `scripts/prove-fix.sh` runs them in a clean worktree at the **base** commit, where each must **fail on an assertion** (not a compile, import or setup error), and at **head**, where each must pass. Both outputs go into EVIDENCE.md. This replaces "the test was red once on my machine" with a check anyone can rerun. *Evidence:* fixture: a test that fails at base only because the file is missing is rejected; a real exploit test passes the check.
- **AC-V5 [A2]** **Changed-test register.** Every existing test that is modified, renamed, skipped or deleted needs a row in `EVIDENCE.md` → *Changed tests*: test name, what changed, and why (e.g. "encoded insecure behaviour: expected a broadcast to a sanctioned address to succeed"). Gate check 19 diffs the test inventory (`test-inventory.sh` from KIT-TEST-001) between base and head and fails on any change without a row. *Evidence:* fixture: a silently deleted test fails the gate.
- **AC-V6 [A2]** **Additive API check.** A contract may declare `api-surface: <command>` (route table, OpenAPI dump or exported-symbol list). Gate check 20 runs it at base and head; a removed or changed entry fails unless an amendment approves it, and additions pass. *Evidence:* fixture: a renamed endpoint fails; a new endpoint passes.
- **AC-V7 [A2]** **Claims need evidence.** In the README, PR body and THREAT_MODEL, any line claiming fixed / mitigated / verified / blocked must cite a finding or AC ID that has a passing evidence row. Gate check 21 lints for claim words without an ID, and for IDs without evidence. *Evidence:* fixture README line "Fixed replay attack" with no ID fails; with `F-3` and green evidence it passes.

**Review**
- **AC-R1 [B]** `harness-review` runs in a **fresh context**: a separate session or subagent, given only the contract, diff, EVIDENCE.md and AGENTS.md. Never the executor's transcript. *Evidence:* the skill text, plus a review record naming the reviewer session.
- **AC-R2 [B]** Each review writes `REVIEW-<id>.md` with a verdict (ship / changes / block), the findings with severity, and the commit it reviewed. *Evidence:* one real review record.
- **AC-R3 [B]** Bypass policy (D4): a merge that bypasses human review requires an independent review record at the merged SHA with no open High/Critical. *Evidence:* the next bypass merge has one.
- **AC-R4 [B]** Review findings enter the same findings ledger as the daily review (§6), so a PR finding and a daily finding never become duplicates. *Evidence:* fixture: the same issue raised by both gets one ID.
- **AC-R5 [A2]** **Findings register with honesty fields.** Each finding records severity, location, and **status**: `confirmed` (reproduced by a proof test or PoC, AC-V4), `suspected` (reasoned, not reproduced), or `rejected` (looked into and found not real, with the reason). Every finding ends as **fixed**, **not fixed (with reason and residual risk)** or **accepted risk**; none can be left without an outcome. The register also keeps a **"checked, nothing found"** list of areas, so coverage can be judged as well as hits. *Evidence:* fixture: a `confirmed` finding without a proof test fails; an open finding with no outcome fails.

**Tracking and state**
- **AC-T1 [A1]** PASS needs evidence: the ledger entry carries `passedAt`, `mergeSha` and `reviewRef`. Check 1 rejects a PASS without them. *Evidence:* fixture.
- **AC-T2 [A1]** Gate check 16 flags a PENDING_REVIEW whose `mergeSha` is on the default branch and older than N days (N from AGENTS.md; default 7). *Evidence:* fixture.
- **AC-T3 [A1]** **Resume drill:** a fresh session on a different machine reads only the repo (plus the D1 state location) and correctly states the current contract, branch, last evidence and next step. *Evidence:* the drill transcript, compared with STATE.md.
- **AC-T5 [A2]** **Agent provenance log** `AGENT_LOG.md`: which agent and model did each step, what it produced, how a human or a second agent verified it (the evidence row), and which agent output was rejected or corrected, with why. The session export is kept beside it only after a redaction pass (secrets, tokens, personal data). *Evidence:* template; check 18 requires it when the manifest asks for agent disclosure.
- **AC-T4 [A1]** Size budget: AGENTS.md ≤ 150 lines; the active ledger holds only FAIL and PENDING_REVIEW, and PASS entries move to `FEATURES.archive.json`. Gate check 17 warns over budget (fails with `--strict`). *Evidence:* fixture.

**Daily review (§6)**
- **AC-D1 [D]** Two runs over the same commit range produce **0 new findings** the second time.
- **AC-D2 [D]** A finding keeps its ID when its lines move (an insert above it) or its file is renamed.
- **AC-D3 [D]** A dismissed finding stays suppressed until the flagged code itself changes; then it comes back once, as `reopen-candidate`.
- **AC-D4 [D]** A finding absent from a later run, in a file that changed, becomes `fixed` with the fixing commit. If it reappears later it becomes `regressed`, not a new ID.
- **AC-D5 [D]** The daily report shows at most N new findings (default 5), sorted by priority; the rest stay in the ledger. A day with no new findings posts no issue, only the run summary.
- **AC-D6 [D]** The review job has read-only repo access and writes only the ledger and the report. Text found in the code is treated as data.

## 5. Gaps and fixes, highest priority first

| # | Gap | Impact | Fix | Slice |
|---|---|---|---|---|
| G1 | **pandapay-be runs the deprecated v1.1 process**: no submodule, no `verify-harness.sh`, no STATE.md, CI never runs the gate | None of the kit's deterministic checks (ledger, containment, RED) protect the repo doing the most work | Migration contract `HARNESS-MIGRATE-001` in pandapay-be, **only after kit v2.7 is released** (kit first). | (consumer, after release) |
| G12 | **No proof controls for external deliverables**: nothing reruns a fix's test against the original code, catches a silently changed test, checks the API stayed additive, or ties README claims to evidence | An agent can say "fixed and tested" and nothing contradicts it | AC-V4–V7, AC-P4/P5, AC-R5, AC-T5 | A2 |
| G2 | **PASS never happens**: 155 PENDING_REVIEW, AGENTS.md says 10 | Nobody can tell what is accepted. Review debt is invisible. | AC-T1/T2. One-time triage: everything merged with green CI and no known defect → PASS with mergeSha; the rest → FAIL or a review queue. David signs the list off once. | A1, then consumer after v2.7 |
| G3 | **State is not durable or shared**: contracts and logs gitignored on one Mac; KIT-TEST-001 in an expiring cloud folder | A new session (or machine) can't resume; work is lost when a folder is cleaned | D1: commit `docs/harness/` (contracts, EVIDENCE, REVIEW, STATE), or a private state repo if confidentiality matters | A1 |
| G4 | **Self-review only**, and bypass merges with zero review | The weakest gate sits exactly where the money paths merge | AC-R1–R3; review runs in a fresh context; bypass needs a review record | B |
| G5 | **Evidence is prose** | "Verified" can't be checked; the 99% bar can't be computed | AC-V1–V3, AC-C1 | A1 |
| G6 | **No intake for external briefs** | An assignment can't be turned into ACs and rubric mapping in a repeatable way | AC-P1–P3 | A1 |
| G7 | **Context budget blown**: 464-line AGENTS.md, 313 KB ledger | BOOT can't do what it says; agents skim and miss constraints | AC-T4; AGENTS.md becomes a map that points to `docs/` | A1, then consumer after v2.7 |
| G8 | **Silent contract changes** | Scope drift has no audit trail | AC-C2 | A1 |
| G9 | **Fragile publishing** (browser uploads, orphan branch) | Slow, and a near-miss | AC-I1–I2, D5 | C |
| G10 | **No daily review** | Bugs merged by bypass are found late, if at all | §6, slice D | D |
| G11 | **"Build to delete" never exercised** | Ceremony grows; cost rises with no measured benefit | Quarterly: turn one component off for one contract, compare outcomes, keep or delete. Logged in `docs/harness/DELETIONS.md`. | later |

### 5.1 Intake: how an assignment becomes acceptance criteria (G6)

1. Copy the brief and rubric verbatim into `docs/harness/intake/<ID>/source/`. Never paraphrase the source.
2. Number each requirement (`R-1…`) with its exact quote. Mark it explicit or implied.
3. Rubric: one row per rubric line, with its weight, the requirements it covers, and how a grader would observe it. **No rubric → write the inferred rubric, mark it INFERRED, and list it under Blocking questions.**
4. Ambiguity log: each ambiguity gets the default assumption and the cost if that assumption is wrong. High-cost ones block.
5. Write the ACs; every R maps to ≥ 1 AC (check 14).
6. Score target = (weighted rubric lines whose ACs all pass) ÷ (total weight). That is the "99%" for an assignment.

### 5.2 Worked intake: the Relay "Software Engineer for Security" brief (excerpt)

This is a dry run of §5.1 on the pasted text, to find what the kit is missing. **It is not the start of the assignment**; that waits for kit v2.7 (D8 covers the deadline risk).

**Requirements (quoted from the brief, shortened only where marked …)**

| ID | Source | Type | Kit control that proves it |
|---|---|---|---|
| R-1 | Item 1 (not received) | — | **BLOCKED: missing input** (AC-P2). Probably the findings/threat-model item; the rubric's "findings coverage and accuracy" depends on it. |
| R-2 | "Fixes for the findings you rank highest" | deliverable | Findings register, ranked (AC-R5) |
| R-3 | "Each fix must come with a test that fails on the original code and passes on yours (demonstrate the exploit, then the mitigation)" | constraint | **AC-V4** `prove-fix.sh` base/head |
| R-4 | "screen the destination against a deny-list … before a transaction is broadcast" | functional | Sprint contract; a proof test that a broadcast to a listed address never reaches the broadcaster |
| R-5 | "A blocked request must return an explainable decision (which rule matched, why)" | functional | AC on the response shape; a test asserting rule ID and reason |
| R-6 | "leave an append-only audit record that an operator can query" | functional | Tests: the record is written before the response, can't be changed or deleted through the API, and the query endpoint returns it |
| R-7 | "Describe how an operator would override a block; implementing the override is optional" | deliverable | Manifest section (AC-P4); optional code tracked as accepted scope, not required |
| R-8 | README additions: what changed, production differences (key custody, network exposure, secrets), three alerts | deliverable | Manifest headings (AC-P4); claims lint (AC-V7) |
| R-9 | "Stay in TypeScript. Keep the public API shape; you may add endpoints and fields." | constraint | **AC-V6** additive API check |
| R-10 | "Existing tests must still pass, unless a test itself encodes insecure behavior … change the test and say so" | constraint | **AC-V5** changed-test register |
| R-11 | "disclose how you used them and include the session link or export" | deliverable | **AC-T5** `AGENT_LOG.md` plus redacted export |
| R-12 | "THREAT_MODEL.md"; "a good threat model will discuss" authentication | deliverable | **AC-P5** threat-model skill, with its out-of-scope section |
| R-13 | "Source code pushed to Github (add julien-uneven)" | human step | Manifest `HUMAN` row: adding a collaborator is a permission change, so it's David's to do |

**Rubric mapping (the brief's four evaluation lines; equal weight assumed, marked INFERRED)**

| Rubric line | Requirements | What a grader would observe |
|---|---|---|
| Findings coverage and accuracy | R-1, R-2 | Register with confirmed / suspected / rejected status, a "checked, nothing found" list, no false positives presented as confirmed |
| Quality of fixes and their tests | R-3, R-9, R-10 | `prove-fix.sh` output red at base and green at head; no regressions; changed tests explained |
| The screening control | R-4, R-5, R-6, R-7 | A test that a blocked address never reaches broadcast; explainable decision; queryable append-only audit |
| Clarity of threat model and README | R-8, R-11, R-12 | Required sections present; every claim cites an ID with evidence |

**Ambiguity log**

| # | Ambiguity | Default assumption | Cost if wrong |
|---|---|---|---|
| A1 | Item 1 and the code are missing | Wait for them | **High**: blocks the findings work |
| A2 | Deadline unknown | — | **High**: decides whether the full kit can ship first (D8) |
| A3 | "Append-only" against what attacker? | Append-only through the service's own API, plus a hash chain so tampering is detectable; DB-level immutability discussed in the threat model | Medium |
| A4 | Address normalisation (EVM checksum case, chain IDs) | Screen on the normalised form per chain, and say so | Medium: a case-variant bypass would be a finding against us |
| A5 | Fail-open or fail-closed if the deny-list can't load | **Fail closed** (refuse to broadcast) | High if wrong for a security role |
| A6 | Session export format | A link if the tool has one, otherwise a redacted export | Low |

### 5.3 Anti-straying controls, in one place

How the kit stops an agent from inventing or wandering, mapped to the controls that enforce it:

| Way an agent strays | Control | Enforced by |
|---|---|---|
| Builds something the brief didn't ask for | Requirement traceability; impact-map containment | Checks 14, 7 |
| Claims a fix it didn't prove | Base/head proof; claims lint | `prove-fix.sh`, check 21 |
| Quietly weakens or deletes a test to go green | Changed-test register | Check 19 |
| Breaks the public API while "fixing" | Additive API check | Check 20 |
| Invents files, paths or results | `[GROUNDED]` paths; evidence rows with exit codes | Checks 6, 15 |
| Forgets a deliverable | Deliverable manifest | Check 18 |
| Passes off guesses as findings | confirmed / suspected / rejected status | AC-R5 |
| Changes scope mid-flight | Amendments table | AC-C2, check 7 |
| Grades its own homework | Fresh-context review | AC-R1 |
| Hides how much an agent did | Provenance log | AC-T5 |

## 6. Daily review automation (slice D)

**Goal:** each day, review what merged to the default branch in the last day. Never report the same issue twice. Remember what was dismissed or fixed. Report only what's new and important.

### 6.1 Flow

```
cron 06:00 Africa/Lagos (+ manual dispatch)
  → range = review-state.last_sha .. origin/main        (nothing new → summary line, stop)
  → deterministic pass: lint / tsc / gate output on the range (reuse CI results when present)
  → model pass: fresh reviewer, given diff + touched files + contracts touched + OPEN/DISMISSED
                findings for those files → findings.json (strict schema)
  → ledger merge (script, not model): fingerprint → match / new / fixed / regressed
  → report: top N new by priority; counts for everything else
  → write ledger + review-state.last_sha (one commit to the ledger location, or an artifact)
```

### 6.2 Finding schema (what the reviewer must emit)

`category` (fixed list: correctness, security, money-flow, data-integrity, concurrency, error-handling, test-gap, performance, maintainability, docs-drift) · `file` · `symbol` (enclosing function or class) · `lines` · `snippet` (the flagged lines verbatim) · `claim` · `evidence` (why, with a call site or test) · `severity` (critical / high / medium / low) · `confidence` (high / medium / low) · `suggested_fix`. A finding without evidence is dropped by the script, not reported.

### 6.3 Identity and de-duplication (two layers)

1. **Fingerprint (exact, deterministic).** `fp = sha256(category | canonical_path | symbol | normalized_snippet_hash)`.
   - `canonical_path` follows renames (`git log --follow -M`), so a renamed file keeps its findings.
   - `normalized_snippet_hash` strips whitespace and comments. **Line numbers are never part of the fingerprint**, so code moving down the file keeps the same ID (AC-D2). This mirrors how SARIF `partialFingerprints` are used.
   - Exact match → same finding.
2. **Near-duplicate (model-judged, bounded).** The reviewer sees existing OPEN and DISMISSED findings for the same file and symbol *before* writing. For anything it reports there, it must either cite an existing ID (`dup_of`) or say in one line why this is different. The script rejects a new finding in a file/symbol pair that already has an open finding in the same category, unless that line is present.

### 6.4 State machine (ledger is append-only events; current state is derived)

| From | Event | To |
|---|---|---|
| — | first seen | `open` |
| open | human accepts → becomes a FEATURES ID | `accepted` |
| open | human dismisses (reason, who, optional expiry) | `dismissed` |
| dismissed | the snippet hash at that fingerprint's symbol changes | `reopen-candidate` (reported once) |
| open / accepted | not found in a run where its file changed | `fixed` (commit SHA recorded) |
| fixed | same fingerprint seen again | `regressed` (same ID, priority bumped) |
| any | reviewer cites `dup_of` | `duplicate` (points to the original) |

Files: `docs/harness/reviews/findings.events.jsonl` (append-only) and `review-state.json` (`last_sha`, last run, counts). IDs are `REV-0001…`. PR reviews (slice B) write to the same ledger (AC-R4).

### 6.5 Prioritisation

`priority = severity_weight × confidence_weight × exposure × age_factor`, where:
- `exposure` = 2 if the file is on a high-stakes path that AGENTS.md declares (money, auth, user data, webhooks, migrations), else 1;
- `age_factor` lifts open findings older than 14 days;
- `regressed` always ranks above `new` at equal severity.

### 6.6 Report

- **New findings > 0:** one GitHub issue titled `Daily review YYYY-MM-DD`, labelled `daily-review`. It contains: the reviewed range, counts (new / open / fixed / regressed / suppressed), the top N new findings (ID, severity, file:symbol, claim, one-line evidence), and links to the ledger.
- **No new findings:** no issue. A check-run or step summary records the run.
- **Weekly:** one roll-up comment with the open-finding trend and the oldest High/Critical. Each person gets one message per day at most.

### 6.7 Where it runs, and what it needs (D6)

| Option | Needs | Note |
|---|---|---|
| **GitHub Actions cron + `anthropics/claude-code-action@v1`** (recommended) | `ANTHROPIC_API_KEY` secret; workflow permissions `contents: read`, `issues: write`; the ledger written to a `harness-state` branch or as a workflow artifact | Runs without anyone's laptop; standard and auditable |
| Claude scheduled task in this app | The repo attached; GitHub access to file issues | No CI secret, but depends on this account and app |

Either way: `git`, `jq`, `node` (ledger script), `gh` for the issue. The kit ships the skill (`skills/daily-review/`), the schema, the ledger script and a workflow template. The consumer declares its high-stakes paths and N in AGENTS.md.

### 6.8 Lightweight build plan

1. **D-1:** schema plus `scripts/review-ledger.mjs` (fingerprint, merge, state machine), with fixture tests for AC-D1–D4. No model involved, fully deterministic.
2. **D-2:** `skills/daily-review/SKILL.md` and the reviewer prompt; a dry run on pandapay-be's last 7 days of merges, written to a file only.
3. **D-3:** workflow template, run in **shadow mode** for 5 runs against a **seeded fixture repo inside the kit** (known planted bugs, a rename, a line shift, a dismissal, a fix and a regression across five scripted commits). No issue is posted; the report is kept as an artifact. David labels each finding useful / noise / duplicate, and the planted bugs measure recall.
4. **D-4:** the template ships in v2.7 when the fixture runs show duplicate rate ≤ 5%, useful ≥ 50% and every planted High found. Turning it on for a product is that product's onboarding contract, after release.

## 7. KIT-TEST-001: go / no-go

**No-go today. Go once slice A1 is approved and merged.** (v0.2 splits slice A: **A1** = traceability, AC IDs, evidence, amendments, PASS evidence, state, size budget; **A2** = the proof controls of §5.3.) KIT-TEST-001 goes between A1 and A2, because A2's changed-test register (AC-V5) is built on KIT-TEST-001's `test-inventory.sh`. Reasons:
- KIT-TEST-001 edits the same files as slice A: `verify-harness.sh` (its checks 11–13 next to A's 14–17), the AGENTS template, sprint-contract and harness-review. Doing it first means rework.
- Its test plan should cite AC IDs and write to EVIDENCE.md. Those exist only after slice A.
- Its contract lives in an expiring cloud folder. It needs D1's durable home first.

Gate to start KIT-TEST-001: slice A1 merged in harness-kit with the gate green in CI, and KIT-TEST-001 re-saved in the durable location with AC IDs. Slice A2 follows KIT-TEST-001. Slices B–D can run alongside, because they touch different files.

## 8. Sequenced plan

Everything in rows 1–8 happens in harness-kit, validated on fixture repos. Nothing is installed on a product before row 8.

| Order | Work | Depends on |
|---|---|---|
| 1 | Approve D1–D9 | David |
| 2 | **Slice A1** (kit): intake skill, AC IDs + criteria block, Amendments, EVIDENCE.md, PASS evidence, checks 14–17, size budget, durable state path | 1 |
| 3 | **KIT-TEST-001** (kit), re-expressed with AC IDs | 2 |
| 4 | **Slice A2** (kit): `prove-fix.sh`, changed-test register, additive API check, claims lint, deliverable manifest, threat-model skill, findings register, provenance log (checks 18–21) | 3 |
| 5 | **Slice B** (kit): fresh-context review, REVIEW record, bypass rule, shared ledger | 2 |
| 6 | **Slice C** (kit): `publish-verify.sh`, publish path | 1 (D5) |
| 7 | **Slice D** (kit): daily review D-1…D-4 on the seeded fixture repo | 5 |
| 8 | **Kit release v2.7**, plus an end-to-end dry run of a whole fixture "assignment" through intake → contract → proof → review → deliverables | 2–7 |
| 9 | First onboarding: whichever comes first of the Relay repo (when received) or **HARNESS-MIGRATE-001** (pandapay-be) | 8 |

## 9. Decisions to approve

| ID | Question | Recommendation |
|---|---|---|
| D1 | Where do contracts, EVIDENCE, REVIEW records and STATE live? | **Committed under `docs/harness/`** in each repo, as current practice does. Keep only scratch under the gitignored `skills/.harness/tmp/`. If a contract can't be public in a public repo, use a private `harness-state` repo for that repo. |
| D2 | AGENTS.md line budget | 150 lines; deeper material moves to `docs/` |
| D3 | Days before an unmerged-to-PASS warning (check 16) | 7 |
| D4 | Bypass merges | Allowed only with an independent review record at the merged SHA and no open High/Critical |
| D5 | Publish path for agent branches | A fine-grained token or GitHub App limited to pushing non-default branches in the two repos, used from the cloud workspace. Merges stay human. Fallback: browser upload, always followed by `publish-verify.sh`. |
| D6 | Daily review runner | GitHub Actions cron with `claude-code-action`, shadow mode first |
| D7 | Who is the independent reviewer? | A fresh Claude session/subagent per review by default; Codex as a second reviewer for money/auth paths |
| D8 | If the Relay deadline lands before v2.7 ships | Release **v2.7-rc** after rows 2–4 (A1, KIT-TEST-001, A2). Those are exactly the controls the brief grades. Onboard the Relay repo on the rc. B–D are not needed for a solo take-home and follow in v2.7. |
| D9 | Session exports in a deliverable | Only after the redaction pass in AC-T5; never committed by default |

## 10. Blocking questions

- **Relay:** item 1 of the brief, the code repo, and the deadline (A1, A2 in §5.2). The deadline decides D8.
- D1: are any contracts too sensitive to commit to `Afropanda-Esports/pandapay-be`?

## 11. Evidence that the workflow is working (measured after rollout)

| Signal | Target |
|---|---|
| Every merged PR has a contract, EVIDENCE.md (all ACs) and a REVIEW record at its merge SHA | 100% from rollout |
| `verify-harness.sh` runs in CI on every PR in both repos | 100% of PRs |
| PENDING_REVIEW older than 7 days after merge | 0, after the one-time triage |
| Resume drill (AC-T3) from a fresh machine | Pass on first try |
| Publish mismatches (`publish-verify.sh` failures that reached a PR) | 0 |
| Daily review: duplicate rate / useful rate (David's labels) | ≤ 5% / ≥ 50% |
| Daily review: second run over the same range | 0 new findings |
| Independent review catches something before merge | Counted per month; zero for 3 months running is a reason to test the reviewer (seed a known bug) |

## 12. FEATURES.json entries (kit)

`KIT-WORKFLOW-003A1`, `KIT-WORKFLOW-003A2`, `KIT-WORKFLOW-003B`, `KIT-WORKFLOW-003C`, `KIT-WORKFLOW-003D`, all FAIL until built. The executor never sets PASS.

## 13. Not fixing, and why

| Item | Why not |
|---|---|
| **Model-based "hallucination detection"** (a second model judging whether text is true) | Unreliable and unauditable. The kit removes the *opportunity* instead: every claim must point at a rerunnable check (AC-V4, AC-V7, check 6). |
| **Coverage or quality thresholds** (e.g. 90% line coverage) | The kit ships no thresholds by design; a coverage number is easy to game. Proof tests per finding and the test-name inventory measure what matters. The consumer's AGENTS.md may still set them. |
| **Agent sets PASS, or merges its own PRs** (OpenAI lets agents squash-merge) | It contradicts the kit's purpose: proof is checked by someone other than the author. PASS and merge stay human. |
| **Daily review blocks merges** | It is advisory. A noisy blocker gets bypassed, and that teaches bypassing. It can become blocking per repo once its measured duplicate and noise rates are low. |
| **Committing raw agent transcripts** | They can contain secrets, tokens and personal data. Exports are kept only after redaction, and only when a deliverable asks (D9). |
| **Our own multi-agent orchestrator** (planner/generator/evaluator runtime) | The kit stays tool-agnostic. It specifies the artifacts and gates; Claude Code, Codex or Cursor supply the agents. |
| **Automatic publishing with merge rights** | Push rights for feature branches only (D5). Merging, deploying and permissions (like adding `julien-uneven`) stay human. |
| **Migrating pandapay-be now** | Kit first, by David's instruction. HARNESS-MIGRATE-001 runs after v2.7. |
| **Triaging the 155 PENDING_REVIEW now** | It's a product-side task. It's done inside HARNESS-MIGRATE-001 with the new PASS-evidence rule, so it's done once, properly. |
| **"Build to delete" experiments (G11)** | They need a stable v2.7 baseline to compare against. Scheduled after release. |
| **Starting the Relay assignment** | Item 1 and the code haven't arrived, and the kit it will run on isn't built. §5.2 is a dry run only. |

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-18 | v0.3: approved; flow set to plan/research → ERD (constraints, rules, features) → sprint contract per slice → … (D10: ERD required for build contracts; D11: intake lives in ERD S0); slicing moved to ERD-KIT-027, slice 1 split into 1a/1b/1c | David: "proceed" and the flow he described | David |
| 2026-12-18 | v0.2: kit-first gate on onboarding; slice A split into A1/A2; proof controls AC-P4/P5, AC-V4–V7, AC-R5, AC-T5 (checks 18–21); §5.2 Relay intake dry run; §5.3; §13; D8–D9; slice D validated on a kit fixture repo | David: changes go into the kit before any product; purpose is no straying, highest quality, proof; Relay brief as extra context | pending |
