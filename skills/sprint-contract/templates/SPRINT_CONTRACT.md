# SPRINT CONTRACT — <FEATURE / CHANGE>

> Written by the **agent**. Approved by the **human** before any test or production code.
> One feature / a handful of files per contract. If it's bigger, split it.
> For `solidity-audit`, prefer `AUDIT_CONTRACT.md` (or embed its sections here).

---

## Work-type profile (required)

Pick **one**:

- [ ] `service` — app/domain logic (TS / Go / Rust / …)
- [ ] `http-api` — HTTP request/response surface
- [ ] `solidity-build` — smart contract implementation or fix
- [ ] `solidity-audit` — use audit contract / sections
- [ ] `ops-docs` — observability, docs, process-only
- [ ] `code-audit` — periodic whole-subsystem quality audit (use `CODE_AUDIT_CONTRACT.md`)
- [ ] `product-erd` — define a new product or feature (use the `erd-authoring` skill)

**Languages / toolchain:** <e.g. TypeScript+Bun, Rust+Cargo, Go 1.22, Solidity+Foundry — cite AGENTS.md>

---

## Pull request (when human asks to publish)

This contract is **committed** at `docs/harness/contracts/<ID>.md` with the change, so CI can check it.
When opening a PR, use the **`create-pull-request`** skill.
Write a detailed, product-facing description (Summary, Problem, Solution, behaviour table, files,
risk, test plan).

Do **not** paste this contract, `FEATURES.json` IDs, harness-review output, or
`<!-- harness-kit:contract:* -->` markers into GitHub.

**No tool attribution** in the PR title, body, or commit messages.

---

## Design source

- **ERD slice implemented:** `<ERD-ID>#<slice>`. Every build contract cites one (D10); only
  `hotfix`, `ops-docs` and audit profiles may say `none`.
- **Inherited rules:** the ERD's `CON-n` that this slice must actively satisfy. Inherited rules can't
  be weakened here; changing one is an ERD amendment.
- The slice's acceptance criteria are **inherited**, not rewritten: cite their `AC-n` in `traces`.

---

## Scope — WILL do

<Exactly what this sprint delivers. Specific. One feature.>

## Scope — will NOT do (this sprint)

<Explicit out-of-scope items and where deferred work should go instead.>

## Target

- **Repo / package:** <which one, and why it's the right home>
- **Not touching:** <repos/modules that must stay untouched>

---

## Branch (feature branch — mandatory)

> Implementation on the default branch is forbidden. The human must confirm the branch name
> before the agent creates or checks out the branch.

- **Default branch:** <e.g. main — detected via `git symbolic-ref` or AGENTS.md; no marker here>
- **Proposed feature branch:** `<e.g. feat/area-001-short-description>`
- **Human confirmed:** <pending — agent asks before checkout / yes + date / alternate name supplied>

---

## Decisions

| Topic | Decision | Status |
|-------|----------|--------|
| <e.g. error shape / storage / skip vs reject> | <locked answer> | Locked / Open |

---

## Tests first (TDD — mandatory for behaviour changes)

> No production code for a behaviour change until these tests exist and fail for the right reason.
> Use **this repo's** runner from `AGENTS.md` (bun/vitest, cargo test, go test, forge test, …).
> N/A for pure docs with no behaviour change; audits use PoC-first in `AUDIT_CONTRACT.md`.

- **Test files to create or extend:**
  - `<path/to/test>` — <what it asserts>
- **Test plan:** the `## Test plan` table from `skills/test-plan/templates/TEST_PLAN.md`, below. A test
  not in it fails gate check 12; files go under the repo's test roots (check 11).
> **A test that never failed proves nothing.** It may be vacuous, or already passing. Record the real
> run — command, exit code, and the failure message — not a prediction of it. A RED that failed on an
> import or path error proves the test file is wrong, not that the behaviour is absent.
>
> **No ERD? Same gate.** Without a design document the success criteria below are the whole story, and
> each must be expressible as a **failing test before work starts**. If you cannot write a test that
> fails today, you do not have a falsifiable criterion and this contract is not approvable.

### RED (recorded before EXECUTE)

- **Command:** `<exact command>`
- **Exit code:** `<non-zero>`
- **Failure reason:** `<the assertion message — not "module not found">`
- **Captured:** `<ISO-8601>`

### Deliverables (graded or handed-over work)

One line per required file and its sections, from the brief at intake (gate check 18). `@threat-model`,
`@findings` and `@agent-log` expand to those templates' sections. `human:` steps are shown, never
marked done by the agent.

```deliverables
D-1 | file: THREAT_MODEL.md | sections: @threat-model
D-2 | file: README.md | sections: <What changed>, <Production differences>, <Alerts>
D-3 | file: docs/harness/findings/<ID>.md | sections: @findings
D-4 | file: AGENT_LOG.md | sections: @agent-log | export: <docs/session-export.md>
D-5 | human: <add collaborator …>
```

### Proof tests (fixes and security work)

One line per proof test. `files` may not exist at base; `prove-fix.sh` copies only them into a clean
checkout of the base, where the command must fail **on an assertion** (not a missing module or a
syntax error), then runs it here, where it must pass. The gate runs it under `--prove`.

```proof
P-1 | proves: AC-<n> | files: <path/to/proof.test> | cmd: <command that runs only this test>
```

API shape that must only grow (one entry per line; removals need an Amendments row; gate check 20):

api-surface: <command that prints routes / exported symbols, e.g. `node scripts/routes.js`>

Gate check 8 (v2.7 contracts) needs a **recorded run**, not a prediction: a date-time, a non-zero
exit, and no `<…>` placeholder left in this block. Paste what actually happened.

**N/A** only when this sprint changes no behaviour (`ops-docs`, `code-audit`, `product-erd`); check 8
fails it under any other profile.

### BASELINE (recorded before EXECUTE — behaviour changes only)

- **Command:** `<full suite from AGENTS.md>`
- **Result:** `<pass/fail counts>`

### GREEN (recorded after EXECUTE)

- **Command:** `<same as RED>` → **exit 0**
- **Command:** `<same as BASELINE>` → **`<counts, compared to baseline>`**

Green-after means nothing without green-before. A count that moved is a regression until explained.

### Vertical slice (when non-trivial)

- **Behaviour delivered:** <user-visible or port-level capability>
- **Touchpoints:** <modules / packages / contracts>
- **TDD order:** red → green → refactor notes
- **Done when:** <checklist aligned with Success criteria / VERIFY>

---

## Impact map

> Mark each path **[GROUNDED]** (verified in repo), **[EDUCATED]** (must re-verify before
> implementing), or **[NEW]**. Never present educated guesses as grounded.
>
> **These markers belong to the impact map only**, and the impact map is a table whose **first cell is
> the path in backticks**. The gate reads that structure: it parses this section's table rows rather
> than guessing which backticked token elsewhere in the contract is a path. A marker used outside this
> table, or a marked row whose first cell is not a backticked path, is a gate failure.

- **Files to change:**
  - `<path>` — <what changes> — [GROUNDED|EDUCATED]
- **Existing symbols/patterns to reuse:**
  - `<symbol / file>` — <the pattern to follow>
- **New files (if any):**
  - `<path>` — <why it's needed> — [NEW]
- **Interfaces / types affected:**
  - `<...>`

---

## Success criteria

Each criterion must be **falsifiable** (command output, status+body, revert, log field, finding ID — not vague “clear error” / “unchanged”).
One line per criterion in the fenced `criteria` block. Gate check 14 parses it: the slice must exist in
the ERD, and every traced ID must be defined there (`R-n`, `CON-n`, `AC-n`, `G-n`, `Dn`).

```criteria
AC-1 | slice: <ERD-ID>#<slice> | traces: <ERD AC-n>, <R-n>, <CON-n> | observable: <command and the output that proves it>
AC-2 | slice: <ERD-ID>#<slice> | traces: <...> | observable: <...>
```

Always also true (checked by the gate, not listed): the diff is confined to the Impact map and
Amendments; work is on the confirmed feature branch; verify commands are green.

## Quality gates (tick or N/A)

- [ ] Falsifiable success criteria (always required)
- [ ] Trust-boundary failure mode documented (typed error / `Err` / revert / 4xx — no uncaught panic/throw across handler/job boundary where applicable) — or **N/A**
- [ ] Partial/optional deps: skip vs reject documented; no wasted I/O when optional dep absent — or **N/A**
- [ ] **http-api only:** request **and** response schema/docs updated; error envelope regression in VERIFY — or **N/A**
- [ ] **solidity-build only:** invariant / access-control / value-flow risks named; declared forge (or equivalent) tests in VERIFY — or **N/A**
- [ ] **solidity-audit only:** `AUDIT_CONTRACT` sections completed; High/Critical have PoC commands — or **N/A**
- [ ] **`product-erd` only:** non-goals explicit; every decision locked or owned with a needed-by;
      slices ticket-ready with functional tests; `FEATURES.json` seed emitted — or **N/A**
- [ ] **behaviour-preserving refactor only:** characterization tests captured and passing **before**
      the change; the same tests pass unchanged after; declared frozen contracts untouched — or **N/A**
- [ ] **`service` / `http-api` / `solidity-build` only:** code-quality gate run
      (the `code-quality-gate` skill); declared lint command recorded; violations = 0
      or carrying documented exceptions — or **N/A**

## Edge cases / failure modes

- <What could go wrong and how it's handled>
- <Anything that would silently break an invariant>

## Threat model

<SKIP for low-stakes changes. REQUIRED if this feature touches money,
authentication, user data, external input, or Solidity funds/authz/upgrades.>
- **Assets at risk:** <what could be lost/exposed/corrupted>
- **Entry points / attack surface:** <new endpoints, inputs, permissions, deps, calls>
- **Threats considered:** <e.g. injection, authz bypass, reentrancy, oracle manipulation>
- **Mitigations in this sprint:** <what handles each threat above>
- **Security review:** run the `security-checklist` skill before merge.

## Blocking questions (gates)

<Anything that must be answered before implementation. If none, write "None.">

---

## Amendments

> Every change to this contract after approval is a dated row here. For a v2.7 contract the gate
> treats a file as in scope only if the Impact map or an Amendments row names it, and **fails if the
> Impact map grew since the PR's base without a matching row** (check 7). The row makes the change
> visible to the reviewer; it does not approve it.

| Date | Change | Reason | Approved by |
| --- | --- | --- | --- |
| — | — | — | — |

## FEATURES.json entry

```json
{
  "id": "<AREA-NNN>",
  "name": "<...>",
  "priority": <n>,
  "verify": "<runnable command from AGENTS.md>",
  "status": "FAIL"
}
```
