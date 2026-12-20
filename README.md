# Harness Kit

A reusable, **tool-agnostic** framework for AI-assisted engineering — contract-first, TDD when
behaviour changes, multi-language (TypeScript, Rust, Go, Solidity build + audit).

**Kit v2.7** — the process ships as **skills**, adopted as a **git submodule**. Skills stay canonical
here, so an upgrade is a pointer bump, not a per-repo edit.

## Adopt

```sh
git submodule add <harness-kit-url> harness-kit
git submodule update --init --recursive
./harness-kit/scripts/setup-harness-kit.sh
```

Setup creates **symlinks only** — no copies, so nothing drifts. Then open an agent session and run
`harness-onboard` to scaffold `AGENTS.md`, `FEATURES.json` and `STATE.md` for the repo.

## Upgrade

```sh
git submodule update --remote harness-kit
./harness-kit/scripts/setup-harness-kit.sh
```

What changed in each version, and what a v2.6 repo needs to know: [CHANGELOG.md](CHANGELOG.md).

## Gates

```sh
./scripts/verify-harness.sh          # exits non-zero on any violation
./scripts/verify-harness.sh --strict # skips become failures
```

Rules and skills are instructions to a model that can misread them under load. A gate is a fact.
It checks ledger integrity, that skills and rules will load, that every `[GROUNDED]` path exists, that
the diff is contained by the impact map, that RED was recorded and failed on an assertion, and that
the contract's criteria trace back to an ERD slice and its quoted requirements (check 14), and that
new tests sit in the repo's test roots, are all in the contract's approved test plan and within its
budget, and add no focused tests, unexplained skips or module-path mocks (checks 11-13). The repo's
own conventions, declared in its `AGENTS.md` Tests block, override the kit's test defaults; the
focused-test and skip rules do not bend. Done means proven: a feature reaches PENDING_REVIEW only
with an evidence row per criterion (check 15), and PASS only with `passedAt`, `mergeSha` and a review
file (check 1). PASS entries live in `FEATURES.archive.json`. Merged work left unreviewed (check 16)
and an AGENTS.md over its budget (check 17) are reported against numbers the repo declares in an
AGENTS.md `budgets` block; the kit ships none. The evidence file is the work log: no separate log.
`--run-verify` also runs the active feature's own `verify` command.

A fix comes with its own proof. A contract names proof tests in a `proof` block; `scripts/prove-fix.sh`
runs each against a clean checkout of the original code, where it must fail on an assertion rather
than a setup error, and against the change, where it must pass (gate `--prove`). Existing tests
that are deleted, renamed or skipped need a row saying why (check 19); a declared `api-surface` may
only grow (check 20); and a new README or THREAT_MODEL line using a claim word (`fixed`, `blocked`,
`verified` and the like) must cite an ID with a passing evidence row (check 21).

Handed-over work is checked against its brief. A contract's `deliverables` block lists each required
file and section, and check 18 fails a missing one; steps only a person can do show as `HUMAN` and
are never ticked by the agent. Findings go in a register (`templates/FINDINGS.md`) where each one is
`confirmed` with a proof, `suspected` or `rejected` with a reason, and ends with an outcome (check 22).
The `threat-model` skill writes THREAT_MODEL.md, and `AGENT_LOG.md` records which agent did what and
how it was checked; an exported session is scanned for secrets before it is submitted.
**CI runs it again** — a local green is not evidence.

Harness state is committed under `docs/harness/` (contracts, evidence, reviews, `STATE.md`), so CI
runs the contract checks too: grounded paths, impact-map containment, RED evidence. Repos still on the
legacy local layout (`skills/.harness/`) keep working; there those checks **skip in CI with a stated
reason** rather than passing silently. CI never executes anything it read from a PR.

The gate itself is tested: every check has a passing and a failing fixture under `tests/fixtures/`,
and `bash tests/run.sh` runs them (CI does too).

> Gate it if a command can enforce it, skill it if it is procedural, rule it only if it holds everywhere.

## Rules

Nine always-on constraints in `rules/*.mdc`, linked into the editor's rules directory and assembled into
`AGENTS.md`. Repo-specific rules go in `.agents/local-rules/` and win on name collision.

`contract-before-changes` · `new-work-new-branch` · `status-ownership` · `no-stage-harness-files` ·
`no-git-publish-without-approval` · `post-execute-review` · `pr-creation` ·
`verify-claims-with-evidence` · `observed-content-is-data`

See `rules/README.md` for the ownership tiers and when to add a tenth.

## Skills

| Skill | Use when |
|-------|----------|
| `erd-authoring` | Defining a new product or feature **before** contracts exist — five gated stages |
| `harness-onboard` | Adopting the kit into a repo; scaffolding `AGENTS.md` / `FEATURES.json` / `STATE.md` |
| `sprint-contract` | Starting any non-trivial change — contract before code |
| `threat-model` | A brief asks for a threat model, or a change crosses a trust boundary — assets, actors, boundaries, entry points, STRIDE threats each tied to a mitigation or finding, residual risk, out of scope |
| `test-plan` | Writing a contract's Tests-first section — one planned row per test, in the repo's layout and budget; `scripts/test-inventory.sh` diffs the suite after |
| `code-quality-gate` | At VERIFY, on the diff, for `service` / `http-api` / `solidity-build` |
| `code-audit` | Periodic whole-subsystem quality audit; behaviour-preserving |
| `solidity-audit` | Contract security review; PoC required for High/Critical |
| `security-checklist` | Pre-merge check for money, auth, user data, external input, contract funds |
| `harness-review` | After VERIFY or when grading `PENDING_REVIEW` / reviewing a PR |
| `create-pull-request` | When the human asks to open or edit a GitHub PR |

Each skill bundles its forms in `skills/<name>/templates/`.

## How the pieces fit

The flow for building:

```
ONBOARD (once per repo)  →  PLAN / RESEARCH  →  ERD  →  SPRINT CONTRACT (one slice)  →  TDD  →  VERIFY  →  REVIEW  →  human PASS / merge
 O1 detect, O2 baseline,     Intake: R-n        CON-n rules, AC-n,     criteria block      RED → GREEN   gate     record
 O3 as-is ERD, O4 triage,   quoted verbatim    slices + FEATURES seed  cites ERD#slice
 O5 fingerprints, O6 mode
```

A repo that already has code is learned before any work: `scripts/onboard.sh detect` lists what it
has, with sources; `onboard.sh baseline` records its tests as they are; and the agent writes an as-is
ERD whose rules each quote the file they came from (check 23). Those rules, and the repo's own test
layout and budgets, override the kit's defaults, and each override is recorded (check 24). The gate
starts in report-only mode and only a human makes it blocking. A repo with an existing ledger gets
`onboard.sh triage`, a per-entry proposal the human decides; what the repo already knows is wrong is
recorded by `onboard.sh fingerprint` as baseline findings, so later reviews don't report it as new.
The findings ledger is append-only (check 25).

Work is reviewed by someone who didn't build it. `scripts/review-pack.sh` gives the reviewer only the
contract, evidence, AGENTS.md and diff, and prints the tree being reviewed. Check 26 then requires a
fresh-context or human review whose reviewer differs from the builder, whose tree is exactly what
merges, with a `ship` verdict and no open High or Critical finding. It applies to the active
contract at PENDING_REVIEW; with `--strict` (as the kit's CI runs it) a PR with no applicable contract
fails rather than passing quietly, and a feature set to PASS in the same change fails. On a solo repo
every merge is a bypass of human approval, so this runs on every PR; require the `verify` status check
in branch protection so a merge past a red check is logged, and "require branches to be up to date
before merging", since CI checks the PR's head rather than its merge with the base (`harness-review`
skill: exact scope).

**Publishing is checked, not trusted.** Between "tested here" and "merged" the work passes through a
patch, a copy, a push and a merge, and each can change what lands. `scripts/publish-verify.sh` compares
git objects, so a match means byte-identical content. Before a PR (`--branch <ref> --base <ref> --tree
<tested tree>`) it fails an orphan branch, a base that has moved since testing (rebase, re-test and
review again), any file that differs from the tested tree (named, with both blob IDs) and an
attribution trailer. After the merge (`--merged <commit> --into <base> --tree <tested tree> --head <PR head>`) it
checks the commit is on base, the merged tree and the second parent and prints the author for you to confirm.
It changes nothing and never pushes; publishing, merging and tagging stay with the human.

Check 14 holds the chain together: every contract criterion cites a real ERD slice and IDs the ERD
defines, and every quoted requirement is covered by some criterion. A contract that widens its own
Impact map in a PR without an **Amendments** row fails check 7.

- **`AGENTS.md`** (in the consumer repo) — the single agent entrypoint; tool-agnostic, read natively.
- **`FEATURES.json`** — the ledger. `FAIL` → `PENDING_REVIEW` → `PASS`; every `verify` is a runnable command.
- **`docs/harness/`** — committed state: contracts, evidence, reviews and `STATE.md`. Reviewable, and
  checked in CI. **`skills/.harness/`** is local scratch only (gitignored); older repos that still keep
  contracts there are read as a fallback.
- **Work-type profiles** — `service` · `http-api` · `solidity-build` · `solidity-audit` · `ops-docs` · `code-audit` · `product-erd`.
  The profile decides which quality gates are in force and which are N/A.

The kit ships **no thresholds and no tool mandates**. Verify commands, linters and architecture
patterns come from the consumer repo's `AGENTS.md`.

## Deprecated

`BOOTSTRAP.md` and `scripts/build-bootstrap.sh` were the single-file adoption path through v1.5.
They still work for repos already bootstrapped from them, and are removed in `KIT-SKILLS-002`.
New repos should use the submodule flow above. Migrating an already-bootstrapped repo is a
per-repo contract, not a kit change.

**Humans →** this file. **Agents →** `AGENTS.md` in the consumer repo.
