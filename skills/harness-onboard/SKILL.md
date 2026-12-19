---
name: harness-onboard
description: >-
  Bootstraps a repository into the harness process: scaffolds AGENTS.md with the
  embedded agent process, FEATURES.json, STATE.md and a slim README pointer, then
  verifies the wiring. Use when adopting the harness kit into a new or existing
  repo, when the user says onboard, bootstrap, set up the harness, adopt the kit,
  or when AGENTS.md is missing its Agent process section.
---

# Harness onboard

> Kit-owned. Edit in the harness-kit repo, not in the consumer repo.

Scaffold a repo into the process. Run once per repo, then re-run after a kit upgrade.

## When to use

Adopting the kit into a repo; recovering a repo whose `AGENTS.md` lost its process section;
verifying wiring after a submodule pointer bump.

## When not to use

Ordinary feature work — that starts at `sprint-contract`.

## Stages

Onboarding a repo that already has code is **learning it first**. The repo's own architecture,
structure, constraints, best practices and rules override the kit's coding defaults unless the human
says otherwise (ERD-KIT-027 CON-12); the kit's controls in CON-13 never bend. **Every stage ends at a
human gate: stop, show what you found, and wait for approval before the next one.**

1. **O1 Detect.** Run `scripts/onboard.sh detect`. It writes `docs/harness/onboard/DETECTED.md`:
   default branch, stack, package manager, commands (each with the file and line it came from), test
   layout, and the convention sources (AGENTS.md, CLAUDE.md, `.cursor/rules`, CONTRIBUTING, ADRs,
   lint and format configs, CI). It guesses nothing it can't point at. **Gate:** the human confirms
   the test command and the scope (which package, in a monorepo).
2. **O2 Baseline.** Run `scripts/onboard.sh baseline "<confirmed test command>"`. It runs the tests
   once and records the result in `docs/harness/onboard/BASELINE.md`. A red baseline is recorded as it
   is, not fixed: later work is compared against it. **Gate:** the human accepts the baseline.
3. **O3 Learn the repo.** Read every convention source and the code, then write
   `docs/harness/erd/ERD-ASIS.md` from `templates/ERD_ASIS.md`: architecture, structure, commands,
   test layout, **Constraints and Rules** (`CON-n | Rule | Source | Quote`), **Divergences from kit
   defaults**, and **Open questions**. Every rule quotes the text it came from; a rule you can't quote
   is an open question, not a rule (gate check 23). Write the repo's conventions into the AGENTS.md
   `tests` and `budgets` blocks, and record each kit default they override under Divergences (check 24).
   **Gate:** the human reviews the as-is ERD and the blocks.
4. **Scaffold, preserving what exists.** `AGENTS.md` is filled from `templates/AGENTS.md` with the
   process from `templates/AGENT_PROCESS.md` embedded; **never overwrite** a filled `AGENTS.md`; add
   only what is missing. Seed `FEATURES.json` and `docs/harness/STATE.md` if absent (a repo keeping
   state in `skills/.harness/` is left there, with how to move it). If the root `README.md` holds real
   setup, move it to a setup doc and link it before writing the slim pointer.
5. **O6 Gate mode.** Start with `- **Gate mode:** report-only` in `docs/harness/STATE.md`: the gate
   prints every result and exits 0, so existing failures are visible without blocking everyone on day
   one. **Gate:** when the human is ready, they set it to `blocking`. The gate never relaxes itself:
   a change that turns `blocking` back into `report-only` fails.
6. **Verify:** `scripts/verify-harness.sh` runs; the as-is ERD's rules quote their sources; AGENTS.md
   names the stack, default branch and real commands; `FEATURES.json` parses; skill links resolve.

O4 (ledger triage) and O5 (fingerprints of pre-existing findings) follow in KIT-ONBOARD-027B.

New work after onboarding adds slices to `ERD-ASIS` by amendment, then contracts as usual.

## Forms

`templates/ERD_ASIS.md` · `templates/DETECTED.md` · `templates/AGENTS.md` · `templates/AGENT_PROCESS.md` · `templates/FEATURES.json` ·
`templates/STATE.md` · `templates/README_POINTER.md`
