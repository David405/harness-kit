# REVIEW — KIT-WORKFLOW-003B

- **Reviewer:** Claude subagent (general-purpose), fresh context
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** c953fe6ea0f39bddb929f9623ee1f63379001637
- **Reviewed tree:** 5b4816f5711c9a025f6ccc8a91f88bd0ed6b4319
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | High | Check 26 passes a record that is the packet's own header pasted unedited. `harness_review.py` `cmd_check` takes `split()[0]` of `Verdict` and `Context`, so the placeholder `ship \| changes \| block` reads as `ship` and `fresh   (or human)` reads as `fresh`. The placeholders `<you: …>` and `<who built it…>` also count as a Reviewer and an Executor that differ. Reproduced: a record holding only the packet header, with nothing filled in, gives `PASS independent review (fresh: <you: agent and model, or your name>; verdict ship; covers this tree)`. D3 ("ship passes") is met by a record where nobody chose a verdict | open |
| R2 | Medium | Check 26 only blocks severities `High`/`Critical` in a `\| … \| Status \|` table. The same REVIEW template still tells the reviewer (§13 and the output template) to use `Critical / Major / Minor / Nit` and to write findings as `### <Severity>: <title>` headings. Reproduced: an open `Major` row passes; a `### Critical: funds lost` heading under `## Findings` passes; `**High**`/`**open**` and `open (will fix)` pass too. A reviewer who follows the template body can record a blocking issue that the gate never sees | open |
| R3 | Medium | The bypass rule is overstated. README, SKILL and contract scope item 4 say "a PR can merge green only with a fresh or human review of its exact tree", but check 26 says nothing when the active feature is `FAIL`, is missing from the ledger, or is `PASS`, and nothing when there is no active contract. A PR can therefore merge code with no review in any of these ways: leave the status `FAIL`, drop the entry, point STATE.md at another contract, or mark it `PASS` (check 1b only wants a 40-hex `mergeSha` and an existing `reviewRef` file, and this same diff shows a PR writing a PASS record). The threat model doesn't mention any of this | open |
| R4 | Medium | `review-pack.sh` builds both the packet and the reviewed tree from `git add -A` on the working tree, so the packet's diff includes any untracked file that isn't gitignored. Reproduced: an untracked `scratch-notes.md` holding "PRIVATE-SCRATCH-NOTE executor reasoning" appears in the packet. That breaks CON-8 / scope item 1 ("never the executor's … notes"). k01 only tests a gitignored file, so this case isn't covered | open |
| R5 | Medium | The packet diff is two-dot (`git diff <base tip> <tree>`), not from the merge base. If master moves after the branch is cut, the reviewer sees master's new commits as deletions made by this change. Reproduced: a `master-only.txt` added on master shows as `deleted file` in the packet. A related CI point: `actions/checkout` on `pull_request` checks out the merge ref, so in CI `HEAD`'s tree is the merge result. When master has moved, check 26 fails in CI but passes locally, and the docs don't say "rebase and re-review whenever master moves" | open |
| R6 | Medium | Amendments 1–3 widen the impact map: the 31 earlier fixtures and `scripts/harness_trace.py` are not in the table. The "Approved by" column says "executor, recorded for review", and REVIEW §0.5 counts an amendment the human didn't approve as a finding. I checked the content (the 31 setups each add exactly one `rv_ok` line, 31 insertions, nothing else; the `harness_trace.py` change is one bookkeeping path) and it is sound, but David still has to approve it | open |
| R7 | Low | The record's `Executor` is not compared with the evidence file's `**Executor:**` line, and `Base` is required but never checked. An executor-written record can name any Executor. Cross-checking the evidence line would be cheap | open |
| R8 | Low | An empty or backtick-only `Context` makes `cmd_check` throw `IndexError`. `run_py` reports this as `harness_review.py check errored: <traceback>`, so it fails safe, but the message is a traceback. The header regex `\s*` can also run across a newline into the next line when a value is empty | open |
| R9 | Low | Smaller documentation and test problems. The contract says `record --source <src> <file>`, but the code takes positional `record <state> <source> <input>`; no amendment covers this. The evidence says "20 under tests/fixtures/review/" and "Amendments 1–2", but there are 21 fixtures and 3 amendments. The Changed-tests rationale "expects the gate to pass" is wrong for `onboard/g01`/`g03`, which expect exactly one failure (missing evidence), though `rv_ok` is still the right change. k01 checks the `## AGENTS.md`/`## Evidence` headings but not their content, and the packet always writes those headings. The template asks the reviewer to write a `findings.json` without giving its schema, and a `findings.json` left in the repo would move the tree | open |

## 0. Contract compliance

**Contract:** `docs/harness/contracts/KIT-WORKFLOW-003B.md`, profile `service`, APPROVED with D1–D5 locked. No tool attribution in the contract or evidence.

### Scope WILL

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Review packet | **Partial** | `review-pack.sh` → `harness_review.py pack` writes the instructions, template, contract, evidence, AGENTS.md and diff, and prints Base and Reviewed tree. But untracked, non-ignored files leak into it (R4), and the diff is two-dot (R5) |
| 2 | Review record header | Met | `templates/REVIEW.md` has the header and findings table |
| 3 | Check 26 | **Partial** | Every listed condition is implemented and has a fixture (c01–c12). "Verdict is ship" can be met by the unfilled placeholder (R1), and "no open High/Critical" misses findings recorded in the template's own other formats (R2) |
| 4 | Bypass rule | **Partial** | Check 26 runs in PR CI and the README covers branch protection. "Merge green only with a review" does not hold for FAIL, missing or PASS status, or with no active contract (R3) |
| 5 | Shared findings ledger | Met | `record` reuses the O5 parser and fingerprints, writes `open` + `source`, and reports the skipped IDs (l01–l04). The CLI shape differs from the contract (R9) |
| 6 | Skill: fresh context | Met | `harness-review/SKILL.md` has a "Fresh context" section; sprint-contract SKILL step 5 now points to it |
| 7 | Dogfood | In progress | This record. Its verdict is `changes`, so check 26 should fail on it, as intended |

### Scope will NOT
No out-of-scope work found: no GitHub API, no daily review, no re-review of merged slices, no PR-body lint. Recording 027B as PASS was declared in the Branch section.

### Impact map vs changed files
Every changed file is in the table except the 31 earlier fixture `setup.sh` files (amendment 1) and `scripts/harness_trace.py` (amendment 3). Both amendments were approved by the executor only (R6).

### Success criteria

| AC | Result | Observable |
|---|---|---|
| AC-1 | Pass with caveat | I reran `bash tests/run.sh review`: 21/21, k01–k04 PASS. The leak case (R4) has no test |
| AC-2 | Pass as worded | c01–c09 and c12 PASS with the named reasons. R1 is a false pass outside the listed cases |
| AC-3 | Pass | b01, c10 and c11 PASS. Note that b01 is c03 run under `--strict --run-verify` |
| AC-4 | Pass | l01: `record: 1 new open finding(s), 0 already recorded`. l02: `… 1 already recorded (REV-0001)`, `events=1`. l03: same ID after an O5 baseline. l04: `PASS  findings ledger (1 events, 1 findings; …)` |
| AC-5 | Pass | I read the SKILL, the template, the README and AGENTS.md; everything listed is described. The bypass wording overclaims (R3) |
| AC-6 | **Untested by me** | The full 248-case suite and the strict gate are claimed locally only, and the evidence itself marks the macOS CI job "confirms on the PR". I did not run the full suite (about 10 min) or macOS. The strict gate including check 26 can't pass on this record, since the verdict is `changes` |

### Quality gates
- Falsifiable criteria: Pass.
- BASELINE, RED and GREEN are recorded with times and counts. RED is 1/20 with k03 marked vacuous, which is honest. k04 has its own RED (0/1).
- Portability: I read `review-pack.sh` (POSIX `sh`, `set -eu`, no bashisms, no here-document holding backticks inside `$( )`) and the `lib.sh` helpers (POSIX). The Python needs 3.7+ (`capture_output`). I found no bash 3.2 problem, but I couldn't run on macOS.

### Changed tests (the 31 fixtures)
`git diff c953fe6 -- tests/fixtures/{deliverables,evidence,onboard,proof}` shows 31 files, 31 insertions, each exactly `+rv_ok`. That matches the evidence list one for one. The changes are legitimate: each of those cases would otherwise gain a second failure from check 26. Only the stated rationale is wrong for g01/g03 (R9).

## Correctness notes

- **Reviewed-tree mechanism.** It is sound for its main purpose. It uses a temporary index from HEAD (or HEAD plus `add -A`), removes the record and the ledger, and runs `write-tree`. k03 and k04 show that the record and ledger appends don't move the tree; c06 shows that a code change after review does. Excluding only two state-dir paths means no code can be hidden from the tree. The exclusion paths come from `state_of(contract)`, while the record path in `check` uses the `state` argument. They agree for `docs/harness`, but would differ if HDIR and the contract's grandparent ever diverge; that is a minor hazard. False-fail cases: an untracked file present when the packet was built but never committed (fails safe), and a master move under CI's merge ref (R5).
- **Ledger `record`.** It is correct and small, and it shares one code path with O5. `known` now maps fp to id, so a skipped finding reports its existing ID.

## Threat model

It is honest that the gate can't prove who wrote a record. But it claims the gate proves the record "carries a `ship` verdict" (R1 defeats this without any intent to cheat) and that review covers every PR (R3). It leaves out the status-field bypasses and the packet leak. Once R1 to R4 are fixed, or the docs are narrowed to match, it would hold.

## Suggested fixes (short)

- **R1:** require the whole value to match: `Verdict` ∈ {ship, changes, block} exactly, `Context` ∈ {fresh, human, self} exactly. Reject `Reviewer` and `Executor` values that start with `<`. Add a fixture with the unedited packet header.
- **R2:** add `Major` to the blocking set, or change the template's §13 to the same scale. Strip `*` and `` ` `` from cells, and match `open` as the first word. Optionally FAIL on `### Critical|High|Major:` headings under Findings. Add fixtures.
- **R3:** either narrow the README, SKILL and contract wording to "a PR that moves its feature to PENDING_REVIEW", or add the missing checks: FAIL when a PR changes code outside the state dir while the active feature is FAIL or absent, and when a PR flips a feature to PASS without the record existing at base. State the rest in the threat model.
- **R4:** build the packet from tracked files plus the index only (`git add -u` and staged new files), or refuse to run while untracked, non-ignored files exist. Add a k01 variant.
- **R5:** diff from `git merge-base base HEAD`, and document that a master move needs a rebase and re-review (or compute the tree from the PR head instead of the merge ref).

## Risk assessment

**Overall risk:** Medium. This is a gate change: a false pass weakens the one control the slice adds, and nothing regresses for consumers who aren't at PENDING_REVIEW.

**Merge recommendation:** Request changes. R1 is a one-line class of fix plus a fixture. R2 to R5 are small. R6 needs David's approval.

## Positive observations

- Tying the review to a git tree hash, and leaving out the record and ledger, is a simple and strong design. The k04 RED is a good catch made before review.
- Fixture coverage is broad and each case names its reason. The RED notes are honest, including the vacuous k03 pass.
- The packet really does exclude gitignored notes and unchanged files, and the reviewer gets a pre-filled Base and tree.

## Could not verify

- The full 248-case suite and the macOS `sh` job (not run; time and platform).
- The strict gate with `--run-verify --prove` on the branch, and CI.
- That `5b4816f` is the tree of the current working copy. I didn't run `harness_review.py tree` in the repo, because it writes git objects and the review rules say not to change repo state. I copied Base and Reviewed tree from the packet.
- I did not record these findings in `reviews/findings.events.jsonl`: the review rules let me write only this record file.
