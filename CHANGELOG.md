# Changelog

## v2.7.0 — 2026-12-20

v2.7 takes freedom away from the agent at every step where it could drift or claim more than it did:
work is traced from an ERD to a contract to evidence, tests are written to fail first, claims must
point at proof, every slice is reviewed by someone who didn't build it, and what merges is checked
against what was tested. Built in slices from ERD-KIT-027; each slice's contract and evidence, and
from slice 4 on its review records, are in `docs/harness/`.

### New gate checks (`scripts/verify-harness.sh`)

- **14 traceability:** each criterion names its ERD slice and the requirements and rules it serves.
- **15 evidence:** one evidence row per criterion, with command, exit code, SHA, time and result.
- **16 stale review:** a PENDING_REVIEW feature merged longer ago than `stale-days` is flagged.
- **17 size:** AGENTS.md stays within the repo's `agents-lines` budget, and the active ledger
  (`FEATURES.json`) holds no PASS entry.
- **18 deliverables** (the files and sections a contract's `deliverables` block lists) and **22
  findings register** (every finding has an outcome), when the contract asks for them.
- **19 changed tests:** a changed, skipped or deleted test must be explained in the evidence.
- **20 API surface:** the contract's `api-surface` command is run at base and head and the change
  in endpoints is reported.
- **21 claims:** a claim added to the docs must cite its proof.
- **23 as-is ERD** rules quote the file they came from, and **24 divergences** from the kit's
  defaults are recorded, when the repo has an as-is ERD (written when it is onboarded).
- **25 findings ledger:** append-only, fingerprinted findings (`docs/harness/reviews/findings.events.jsonl`).
- **26 independent review:** a PENDING_REVIEW change needs a fresh-context or human review of the
  exact tree that merges, by someone other than the executor, verdict `ship`, no open High or
  Critical finding.
- Also: PASS records carry `passedAt`, the 40-hex `mergeSha` and `reviewRef`; the RED record must
  show a real failing run; `--prove` runs a contract's proof commands at base (must fail on an
  assertion) and at head (must pass). A repo can declare report-only gate mode while it is being
  onboarded; it can move to blocking but not back (fixtures `onboard/g04`, `g05`), and the agent
  refuses to change the mode (`onboard/c03`).

### New scripts

- `scripts/review-pack.sh`: the review packet (contract, evidence, AGENTS.md, diff from the merge
  base) from a clean commit.
- `scripts/publish-verify.sh`: before a PR, the branch shares history with base, is on base's
  current tip, has exactly the tested tree (each differing file named) and carries no attribution;
  after the merge, the merge commit is on base with the tested tree and the branch head as its
  second parent, and the author is printed for you to confirm (`publish/m01`).
- `scripts/harness_findings.py`: `record`, `resolve` and `check` for the findings ledger.
- Onboarding for brownfield repos (`skills/harness-onboard`): learn the repo's own commands,
  structure and rules first; they override the kit's defaults.

### Upgrading from v2.6

```sh
git submodule update --remote harness-kit
./harness-kit/scripts/setup-harness-kit.sh
```

A v2.6 contract (no `criteria` block) is skipped by the new checks: the gate passes it in its default
mode, but with `--strict` a skip counts as a failure (fixtures `proof/v26-contract-skips`,
`review/c11-v26-skips`, `deliverables/d08-v26-skips`). So finish v2.6 work, or move it to a v2.7
contract, before turning `--strict` on.

PASS entries a v2.6 repo already has stay in `FEATURES.json` at first: without a
`FEATURES.archive.json` the PASS-record and ledger-size checks SKIP (`evidence/r08-v26-ledger-skips`).
To adopt v2.7, in one change: create `FEATURES.archive.json`, move every PASS entry into it, and mark
each with `"evidence": "pre-2.7"` (it then needs no `passedAt`, `mergeSha` or `reviewRef`). The marker
is accepted only in the change that creates the archive (`evidence/r10-adoption-allows-markers`);
added later, it fails (`evidence/r05-pre27-added`). A PASS entry left in `FEATURES.json` after that is
a WARN, so `--strict` fails it (`evidence/z04-pass-in-active`).

For new work:

- write contracts from the v2.7 template (`skills/sprint-contract`), in `docs/harness/contracts/`;
- record each new PASS in `FEATURES.archive.json` with `passedAt`, `mergeSha` and `reviewRef`;
- give each PENDING_REVIEW change a review record in `docs/harness/reviews/` (check 26);
- declare your own numbers in an AGENTS.md `budgets` block (checks 16 and 17); the kit ships none.

A repo that already has code is onboarded with `scripts/onboard.sh` (`skills/harness-onboard`).

### Deferred to v2.8

- The daily review (KIT-WORKFLOW-003D, ERD-KIT-027 AC-16).
- A generic publish script: one was built in slice 5 and taken out after four reviews each found a
  way for code to run before the push prompt (amendment 5 of `docs/harness/contracts/KIT-WORKFLOW-003C.md`); their records (`docs/harness/reviews/KIT-WORKFLOW-003C-review1.md`
  to `-review4.md`) are its design input.
- `python3 -I` for the gate's own Python calls.
- F2 (prose verify commands) and F16 (suite speed).

### Built in slices

| ERD-KIT-027 slice | Feature | PR |
|---|---|---|
| 1a, 1b, 1c | KIT-WORKFLOW-003A1a, -003A1b, -003A1c | #23, #24, #26 |
| 2 | KIT-TEST-001 | #25 |
| (hotfix after 1a) | KIT-GATES-003 | #27 |
| 3 | KIT-WORKFLOW-003A2a, -003A2b | #28, #29 |
| 7 | KIT-ONBOARD-027A, -027B | #30, #31 |
| 4 | KIT-WORKFLOW-003B | #32 |
| 5 | KIT-WORKFLOW-003C | #33 |
| 8 | KIT-RELEASE-027 | this release |

Each feature's contract and evidence, under `docs/harness/contracts/` and `docs/harness/evidence/`,
says what it added. Slice 6 (the daily review) is deferred, above. The PR numbers are from each entry's notes in
`FEATURES.archive.json`.

### Known issues

Open in the findings ledger (`docs/harness/reviews/findings.events.jsonl`, REV-0003 to REV-0008),
all Low, from slice 5's review 5:

- REV-0003: slice 5's contract and evidence still describe the removed publish script as current.
- REV-0004: count errors in slice 5's evidence.
- REV-0005: `publish-verify.sh --merged` ignores `--head` for a one-parent (squash or rebase) merge,
  and scans only the last commit's message.
- REV-0006: attribution is checked in commit messages, not in author or committer identities.
- REV-0007: `harness_publish.py` accepts repeated and foreign options silently, fails when run through
  a symlink, and reports a mode-only change as a differing file with equal blob IDs.
- REV-0008: the docs don't say to run `publish-verify.sh` from a trusted copy, not from the clone
  under test.

Also: a PASS record is checked for its form (date, a 40-hex `mergeSha`, a `reviewRef` file that
exists), not for whether the merge commit is real or the review record is complete; the end-to-end
fixture passes with a zero `mergeSha` and a one-line review file. Found by slice 8's review.
