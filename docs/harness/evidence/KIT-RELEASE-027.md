# EVIDENCE — KIT-RELEASE-027

Branch `feat/kit-027-s8-release` from `master` at `ea4d919`. Committed locally for review; never pushed from here.

**Executor:** Claude (Opus 5.5), the session that built this slice.

## Criteria

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `bash tests/run.sh e2e` → e01, e02, e03 | 0 | e01: on a fixture assignment carried through the whole flow (ERD; approved contract with RED, a grounded impact-map row, a test plan, an API surface, a proof block and a deliverables manifest; skills, rules, budgets; an as-is ERD quoting the repo's own rule, with a divergence; threat model, README sections, findings register; an earlier PASS with its review; a ledger finding; then the fix, a proof test, a new endpoint, the finding resolved and a fresh-context review of the exact tree), `verify-harness.sh --strict --base origin/main --run-verify --prove` exits 0 with "harness verify: green (0 skipped)", and the PASS line of every check is asserted (1, PASS records, 2, 3, skills, rules, 6, 7, 8, 14, 15, 26, 19, 21 with a README claim citing F-1, 18, 22, 23, 24, 25, test layout and a test plan row for the proof test, focused tests, mocking, 16, 17, verify command, proof P-1, 20, 10, 9), with no FAIL, WARN or SKIP line; the full output is below. Mocking and check 24 pass trivially (below). e02: without the review, exit 1 with check 26 the only failure. e03: a verify command that exits 1 fails the gate, the only failure | 5f87a96 | 2026-12-20T15:40:51Z | Pass | |
| AC-2 | read `CHANGELOG.md` and `README.md`; `python3 -B scripts/harness_findings.py check docs/harness origin/master` | 0 | CHANGELOG v2.7.0: checks 14–26, `review-pack.sh`, `publish-verify.sh`, `harness_findings.py`, onboarding, the upgrade steps (including that `--strict` fails a v2.6 contract's skips), a slice/PR table, the deferred items and the known issues; README says Kit v2.7 and links it. The ledger check prints "PASS findings ledger (10 events, 8 findings; append-only since base)". The strict gate on this branch (`--strict --base origin/master --run-verify --prove`, 2026-12-20T15:41:16Z) exits 1 before the review exists, with check 26 its only failure; its check 25 prints the same line. Every CHANGELOG statement about behaviour cites the fixture that asserts it. The ledger's 8 new lines are listed below this table | 5f87a96 | 2026-12-20T15:40:51Z | Pass | the packet leaves the ledger out (see below) |
| AC-3 | `bash tests/run.sh` four ways on Linux; `shellcheck -x scripts/*.sh tests/run.sh` and `shellcheck -s bash tests/lib.sh`; `FIXTURES_DIR=tests/selftest bash tests/run.sh` | 0, 0, 1 (the self-test must exit 1) | 299/299 under `sh` (dash on this Linux), `dash`, `bash --posix` and a symlinked `TMPDIR`: three distinct shells; shellcheck clean; self-test exit 1 | 5f87a96 | 2026-12-20T15:40:51Z | Pass (Linux) | macOS `sh` (bash 3.2) is the fixtures-macos CI job on the PR, before merge |

### The findings ledger

`docs/harness/reviews/findings.events.jsonl` is left out of the review packet and of the reviewed tree by design (KIT-WORKFLOW-003B): a ledger line added after a review must not invalidate it. So the 8 lines this branch appends are copied here verbatim (`tail -8` of the file), where a reviewer reads them. The packet's own header names only the review record as left out; the ledger is left out the same way (`scripts/harness_review.py tree`).

```jsonl
{"id": "REV-0003", "event": "open", "fp": "ee1f27b37b938e76e2bf2b0fcb6475b5e4e279432a9934294303b4df8860f59a", "category": "docs", "path": "docs/harness/evidence/KIT-WORKFLOW-003C.md", "symbol": "header", "snippet_hash": "8d345c3e5f5510b5e14e4de10cb6904c31cdb4544947440415b1b65236066251", "severity": "low", "claim": "003C contract and evidence still describe the removed publish-patch.sh in the present tense (review 5 R1)", "sha": "ea4d919", "at": "2026-12-20T14:41:37Z", "by": "review:KIT-WORKFLOW-003C", "source": "review:KIT-WORKFLOW-003C"}
{"id": "REV-0004", "event": "open", "fp": "8316f477050733102ea749de7f6a4ff0bde711e48380fedd90a1ed057bbdfd4a", "category": "docs", "path": "docs/harness/evidence/KIT-WORKFLOW-003C.md", "symbol": "BASELINE / RED / GREEN", "snippet_hash": "0e5d26a0ff83a9aa71d84446887b1dcb9fe45d93b831e8d8a7bf67527ef4888a", "severity": "low", "claim": "003C evidence counts inconsistent: amendment-3 GREEN line, AC-5 row cites r01-r04 but uses r05 (review 5 R2)", "sha": "ea4d919", "at": "2026-12-20T14:41:37Z", "by": "review:KIT-WORKFLOW-003C", "source": "review:KIT-WORKFLOW-003C"}
{"id": "REV-0005", "event": "open", "fp": "999773e5985f26b4282783d01beda68fc7a5f2d1ba0d7b26540a7b550280870a", "category": "correctness", "path": "scripts/harness_publish.py", "symbol": "merged_mode", "snippet_hash": "139d75e42b87d4a5acbb4c6ff4236a7cafe762f4bb80f0fbf705e58ba0fc4a36", "severity": "low", "claim": "--head is ignored for one-parent merges and only the last commit's message is scanned, without saying so (review 5 R3)", "sha": "ea4d919", "at": "2026-12-20T14:41:37Z", "by": "review:KIT-WORKFLOW-003C", "source": "review:KIT-WORKFLOW-003C"}
{"id": "REV-0006", "event": "open", "fp": "09a91b977eb62e26e86fe77fc94a0c2db483193ef03717ed5a8a72ddedd7544c", "category": "correctness", "path": "scripts/harness_publish.py", "symbol": "attribution", "snippet_hash": "61121f98cd72a6ad396a593e911b5114440e5983948870ae04de90288d1cfd38", "severity": "low", "claim": "attribution scan reads commit messages only, not author or committer identity (review 5 R4)", "sha": "ea4d919", "at": "2026-12-20T14:41:37Z", "by": "review:KIT-WORKFLOW-003C", "source": "review:KIT-WORKFLOW-003C"}
{"id": "REV-0007", "event": "open", "fp": "c826f1d825614ce2c6e1037fcb79289f7b10f4209b5d6b3069e5009c0e5c44e5", "category": "correctness", "path": "scripts/harness_publish.py", "symbol": "main", "snippet_hash": "4177828479488c35c75bef9155178edb6797da44befc6457c06f17b95a25a3c4", "severity": "low", "claim": "repeated and foreign options accepted silently; script fails through a symlink; mode-only changes reported with equal blob IDs (review 5 R5)", "sha": "ea4d919", "at": "2026-12-20T14:41:37Z", "by": "review:KIT-WORKFLOW-003C", "source": "review:KIT-WORKFLOW-003C"}
{"id": "REV-0008", "event": "open", "fp": "3db02cfb1706437127c461f7cbb2bdccc82456e2e246dff194e8afa6b2d095b6", "category": "docs", "path": "AGENTS.md", "symbol": "Publishing", "snippet_hash": "0e3b6e68297cc2871d7d50bf5519f9fdd88ed366defa7acd4fef8f0d96e3574d", "severity": "low", "claim": "docs don't say to run the verifier from a trusted copy rather than the clone under test (review 5 R6)", "sha": "ea4d919", "at": "2026-12-20T14:41:37Z", "by": "review:KIT-WORKFLOW-003C", "source": "review:KIT-WORKFLOW-003C"}
{"id": "REV-0001", "event": "fixed", "fp": "12bb3c31ea984682cfbd6c5e401fbeb4435877496a402513d5d0d9eea996632b", "category": "correctness", "path": "scripts/harness_review.py", "symbol": "tables", "snippet_hash": "26fad7ce3674472da0ac1e1d163b0dcf77146144829fa9a3decece32d73c8f2a", "severity": "low", "claim": "Review 3 R1: findings-table header cells aren't normalised; **Severity**, 'Status (open/fixed)' or synonyms hide the table, so an open High passes", "sha": "b7387407d0d7c28b5a7456de554030277827feb1", "at": "2026-12-20T14:41:37Z", "by": "contract:KIT-RELEASE-027", "source": "contract:KIT-RELEASE-027"}
{"id": "REV-0002", "event": "fixed", "fp": "85d52df8118b023a21dfa1421ca43a04d7323dacd29ad9fe2458ea15aba9e9f8", "category": "correctness", "path": "scripts/harness_review.py", "symbol": "work_files", "snippet_hash": "a9727d6d98ec5f2b23ea499816eb7b061171b00f30372a55ada37c1ca03c3522", "severity": "low", "claim": "Review 3 R2: rename detection hides a work file moved into evidence/ or reviews/ under a PASS contract; use --no-renames", "sha": "b7387407d0d7c28b5a7456de554030277827feb1", "at": "2026-12-20T14:41:37Z", "by": "contract:KIT-RELEASE-027", "source": "contract:KIT-RELEASE-027"}
```

`b738740` is slice 5's merged change commit; `ea4d919` (the open events' recording commit) is this branch's base. `git show` on the merged PR shows the lines.

### e01's gate output

The strict gate's output on the end-to-end assignment, from `VERBOSE=1 bash tests/run.sh e2e/e01-assignment-whole-flow-green` (2026-12-20T15:28:32Z, at the tested commit):

```
harness verify
PASS  FEATURES.json: parses, statuses legal, verify fields runnable
PASS  PASS records (1 in the archive; 0 pre-2.7)
PASS  every PENDING_REVIEW feature has a contract file
PASS  STATE.md current contract exists (docs/harness/contracts/FX-001.md)
PASS  skills: frontmatter valid (retrievable)
PASS  rules: frontmatter valid, will load (from rules)
PASS  contract impact map: 1 [GROUNDED] path(s) verified
PASS  diff is contained by the contract impact map
PASS  RED: recorded run (2026-12-19T10:00:00Z, exit 1)
PASS  traceability (1 criteria, 1 ERD(s))
PASS  evidence (1 criteria, 1 rows)
PASS  independent review (fresh: Reviewer agent (fresh context); verdict ship; covers this tree)
PASS  changed tests (none)
PASS  claims (1 added, all cite passing evidence)
PASS  deliverables (3 files, 12 sections)
PASS  findings (1: 1 confirmed; every finding has an outcome)
PASS  as-is ERD sources (ERD-ASIS: 1 rules, all quoted from their sources)
PASS  divergences recorded (no kit defaults overridden)
PASS  findings ledger (2 events, 1 findings; append-only since base)
PASS  test layout (kit default roots)
PASS  test plan (0 behaviour + 1 proof, budget 12)
PASS  focused/skipped tests
PASS  module-path mocking (none added)
PASS  stale review (no PENDING_REVIEW merged more than 7 days ago)
PASS  size (AGENTS.md 6/150 lines; active ledger holds no PASS)
PASS  verify command for FX-001 (bash tests/run.sh) exited 0
PASS  proof P-1: fails at base on an assertion (exit 1), passes at head
PASS  api surface (2 at base, 3 at head: 1 added, none removed)
PASS  STATE inbox: inbox references only open work
PASS  on a feature branch (feat/x)
harness verify: green (0 skipped)
```

Still trivially true on this assignment: module-path mocking (no mock added) and check 24 (its divergence row overrides nothing the gate enforces). Every other check runs on real input.

## BASELINE / RED / GREEN

- **BASELINE** 2026-12-20T14:39:11Z–14:45:21Z, `ea4d919` with only the 003C PASS record changed: 296/296. The runner lists its fixtures when it starts, before `tests/fixtures/e2e/` existed, so the RED run at 14:41:22Z (same checkout) did not change what BASELINE ran.
- **RED** 2026-12-20T14:41:22Z: `bash tests/run.sh e2e` without `e2e_repo`: exit 1, 0 of 2 passed (setup). See the contract for why an assertion RED isn't possible for e01 itself.
- **Review 1** (fresh context): verdict changes, 6 Medium, 7 Low; record `docs/harness/reviews/KIT-RELEASE-027-review1.md`. Amendment 1, within the approved scope.
- **RED for amendment 1** 2026-12-20T15:05:02Z: the new expectations against the previous helper: exit 1, 1 of 3 passed. These are assertion failures: e01 missed the PASS lines of the checks the old assignment never ran, and e03 exited 0 where a failing verify command must fail.
- **GREEN (before review 1)** 2026-12-20T14:59:17Z: 298/298 under each of the four shells (296 earlier, unchanged, plus 2 new); shellcheck clean; self-test exit 1.
- **GREEN (before review 2)** 2026-12-20T15:20:41Z: 299/299 under each of the four ways, run two at a time in parallel from 2026-12-20T15:06:41Z (each run about 7 minutes); shellcheck clean; self-test exit 1.
- **Review 2** (fresh context): verdict changes, 3 Medium, 7 Low; record `docs/harness/reviews/KIT-RELEASE-027-review2.md`. Amendment 2, within the approved scope.
- **RED for amendment 2** 2026-12-20T15:26:59Z: e01's tightened expectations (claims, test layout, test plan on real input) against the previous helper: exit 1, 2 of 3 passed, e01 missing those three PASS lines.
- **GREEN** 2026-12-20T15:40:51Z: 299/299 under each of the four ways, two at a time in parallel from 2026-12-20T15:28:34Z; shellcheck clean; self-test exit 1.
- **Tested code:** commit 5f87a96, tree 0ed049b0cdb6522601d5521db18bb60fbf2ea3c9. Between it and the reviewed commit only this evidence file changes.

## Changed tests

No existing test was changed, renamed, skipped or deleted. `tests/lib.sh` gained `e2e_repo`; earlier helpers are untouched. Amendment 1 rewrote `e2e_repo` (this slice's own helper) and e01's expectations, and added e03. Amendment 2 gave the assignment a test plan row and a cited claim, and tightened three of e01's lines.

## Log

- Recorded KIT-WORKFLOW-003C PASS (David, 2026-12-20, "proceed"): archived with merge `ea4d9197c6d01649472ca885079ac3e56eca9a19` and review `docs/harness/reviews/KIT-WORKFLOW-003C.md`; `harness_evidence.py records` PASS (38 records). Before that, `publish-verify.sh --merged origin/master --into origin/master --tree 91d014e… --head b738740…` printed `publish-verify: ok` (tree identical, second parent the branch head, no attribution), and CI run #14 on the PR completed successfully (Linux and macOS).
- Contract approved by David 2026-12-20 ("proceed"), D1 as proposed.
- `tests/lib.sh` `e2e_repo`: built by running the strict gate on a prototype and adding what each failure asked for: a PASS record's `reviewRef` file, a skill, a rule with `alwaysApply`, a `[GROUNDED]` impact-map row, a Test plan line, a `tests/run.sh` for `--run-verify`. Nothing in the gate was changed to make it pass.
- `tests/fixtures/e2e/e01-assignment-whole-flow-green`, `e02-assignment-without-review-fails` (new).
- Findings ledger: `harness_findings.py record docs/harness review:KIT-WORKFLOW-003C` with review 5's six Lows (REV-0003–REV-0008, open), then `resolve … REV-0001` and `REV-0002 contract:KIT-RELEASE-027 b738740`; `check` PASS.
- `CHANGELOG.md` (new), README "Kit v2.7" and a CHANGELOG link under Upgrade; KIT-WORKFLOW-003D stays FAIL with its deferred note (D1).
- Amendment 1 (review 1): `e2e_repo` rebuilt from the existing helpers (`svc`, `proof_test`, `proof_block`, `api_surface`, `manifest`, `tm_file`, `register`, `asis_erd`, `harness_findings.py record`/`resolve`) so every check runs on the assignment; e01 asserts each check's PASS line; e03 added. CHANGELOG corrected: my first version said v2.6 contracts "keep passing", but the new checks SKIP them and `--strict` fails a skip; it also put report-only mode on every repo, where it applies to onboarded ones. Both are fixed, with upgrade steps, a slice/PR table and the PASS-record known issue (review 1 R6).
- The strict gate on this branch (not only `harness_findings.py check`) is run before the review packet and before publishing; its result with this slice's review is recorded by check 26 and by CI on the PR.
- Amendment 2 (review 2): AC-2's gate run gets its own exit (1, check 26 only) instead of being folded into a 0 (R1); the assignment's test plan and claims now run on real input (R2); the CHANGELOG tells a v2.6 repo how to move its PASS entries (one change, `"evidence": "pre-2.7"`), says check 17's active-ledger half is a no-PASS rule, and cites a fixture for each behaviour it states (R3–R5); smaller CHANGELOG and known-issue wording (R6, R7); the ledger lines are verbatim and e01's output is pasted (R8, R10); STATE.md updated (R9).
- Verification: BASELINE, RED and GREEN above.
