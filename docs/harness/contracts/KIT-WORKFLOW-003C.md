# SPRINT CONTRACT — KIT-WORKFLOW-003C: publishing that can't silently go wrong

**Status:** APPROVED 2026-12-20 by David ("proceed"), D1–D4 as proposed. **Kit:** `master` at `ff00f03` (v2.7-rc + 7b + slice 4).

## Work-type profile (required)

- [x] `service`: `scripts/publish-verify.sh`, `scripts/publish-patch.sh` and the review-3 fixes are code with fixture tests; docs are docs.

**Toolchain:** bash, git, grep, sed, python3 (CON-4). Tests: `bash tests/run.sh publish` (and all). Linux `sh` (dash) and macOS `sh` (bash 3.2) (F7, F11).

## Design source

- **ERD slice implemented:** ERD-KIT-027 slice 5. Done signal **AC-15**: "`publish-verify.sh` catches an orphan branch and a blob mismatch" (KIT-WORKFLOW-003 AC-I1, AC-I2). ERD row: "Fixture: orphan branch fails; mismatched blob fails; good branch passes".
- **Gap closed:** KIT-WORKFLOW-003 G9, fragile publishing: a browser upload created an orphan branch on pandapay-be that only a hand-run blob-ID comparison caught. Since then every slice has been published by a hand-written `publish-<slice>.sh`, and every merge checked by hand (merged tree identical to the tested tree, the author, no attribution). Those checks belong in the kit.
- **Carried from slice 4's review 3** (D4): REV-0001, REV-0002 and two wording items.
- **Requirement:** **R-1** ("proof the work that has been done"), **R-9** (results stay traceable).
- **Rules actively satisfied:** **CON-4**, **CON-6**, **CON-7** (push, merge, tag stay human), **CON-9** (no attribution), **CON-11**.

## Problem

Between "tested here" and "merged on master" the work passes through hands: a patch, a copy, a push, a PR, a merge. Each step can silently change what lands. A branch can be created without the base's history (an orphan), a file can be re-encoded or left out, an upload can pick up an older copy, a commit can gain an attribution trailer, or master can move so that what merges isn't what was tested. Today the only defence is the executor remembering to compare tree hashes after the fact.

## Scope — WILL do

1. **`scripts/publish-verify.sh`**, two modes, each printing PASS/FAIL lines and exiting non-zero on any failure:
   - **branch** (`--branch <ref> --base <ref> --tree <expected tree>`), before a PR is opened or reviewed:
     - the branch shares history with base (an orphan branch fails: "no common history with <base>");
     - it is built on the current tip of base (a stale base fails: "base has moved since this was tested: rebase and re-test", D2);
     - its tree equals the expected tree; otherwise every differing file is named with both blob IDs, plus files missing or extra;
     - no commit in `base..branch` carries an attribution trailer (`Co-Authored-By`, "Generated with …").
   - **merged** (`--merged <merge commit> --into <base> --tree <expected tree>`), after David merges (the commit must be on base, amendment 3):
     - the merge commit's tree equals the expected tree; its second parent is the branch head; no attribution in the merged commits.
     - It also prints the change's author, for the human to confirm.
2. ~~`scripts/publish-patch.sh`~~: removed from v2.7 by amendment 5 (David, option A); its four reviews' findings are the design inputs for a v2.8 version.
3. **Review-3 follow-ups** (from KIT-WORKFLOW-003B's third review):
   - **REV-0001:** findings-table header cells are normalised like row cells (bold, backticks, a trailing parenthetical); `Sev`/`State` count as synonyms.
   - **REV-0002:** `work_files` uses `git diff --no-renames`, so a file moved into `evidence/` or `reviews/` under a PASS contract shows its deletion. The PASS-at-base branch prints a PASS line for a bookkeeping-only change, like its sibling.
   - **R3 wording:** the `harness-review` skill's scope sentence says a PR that edits the gate itself also passes, as an accepted limit.
   - **R4:** KIT-WORKFLOW-003B's evidence gets a correction note on the AC-1–AC-5 timestamps. It's history, so the rows stay and a dated note is added.
   - **`harness_findings.py resolve <state> <REV-id> <source> <sha>`** appends a `fixed` event for an existing finding (same ID and fingerprint). REV-0001 and REV-0002 are recorded fixed in slice 8, against the merged commit (amendment 5).
4. **Docs:** README (publishing section), the AGENTS.md publishing step, `harness-review` SKILL. (The handoff process, outside the repo, moved out of scope by amendment 1.)

## Scope — will NOT do (this sprint)

- Merging or tagging from the kit. The only GitHub call is `gh pr create`, after the push, which stays behind David's `y` (CON-7).
- The daily review's other states (`regressed`, `reopen-candidate`, …): slice 6. This slice adds only `fixed`, for REV-0001/0002.
- Verifying a remote's branch protection settings.
- Rewriting the merged slices' publish scripts; they stay in `scripts/done/` as history.

## Target

- **Repo:** `David405/harness-kit`.

## Branch (feature branch — mandatory)

**Proposed:** `feat/kit-027-s5-publish-verify`, from `master` at `ff00f03`. Confirmed by David 2026-12-20. It also records KIT-WORKFLOW-003B PASS (David, 2026-12-20, "proceed").

## Decisions (D1–D4 need David)

| # | Topic | Proposal | Alternative | Status |
|---|---|---|---|---|
| D1 | The publish path (AC-I2) | ~~The kit ships `scripts/publish-patch.sh`~~ Amendment 5: hand-made per-slice scripts, each running `publish-verify.sh --branch` before its push prompt | (the alternative, now chosen) | Approved, then changed by amendment 5 (David, 2026-12-20) |
| D2 | Base moved since testing | **Fail**: rebase, re-test and (if reviewed) re-review, because what merges must be what was tested and reviewed | Warn, and let the PR's strict CI catch any breakage | Approved (David, 2026-12-20) |
| D3 | Post-merge check | Include `--merged`: it replaces the hand-run tree comparison after every merge | Leave the post-merge check manual | Approved (David, 2026-12-20) |
| D4 | Review-3 follow-ups | Fixed in this slice (small, and the two code ones are in the ledger as open) | Their own hotfix contract | Approved (David, 2026-12-20) |

## Tests first

### BASELINE
2026-12-20T06:55:12Z–07:00:21Z, `bash tests/run.sh` at `ff00f03` (only the ledger and STATE.md bookkeeping changed): exit 0, **270/270**.

### RED (recorded before EXECUTE)
2026-12-20T07:00:28Z: `bash tests/run.sh publish`, `review` and `onboard-ledger` against the unchanged `ff00f03` scripts: each run gave exit 1, **0 of the 24 new cases passed**, no SETUP-ERROR. The 13 publish-verify cases exited 2 (no `scripts/publish-verify.sh`), the 5 publish-patch cases exited 127 or lacked their lines (no `scripts/publish-patch.sh`), c33/c34 exited 0 where an open High should fail, c35 lacked its FAIL line and c36 its PASS line, and r01/r02 lacked their `resolve` output. The 62 other cases in those groups passed (43 of 47 in review, 19 of 21 in onboard-ledger).

### RED for amendment 1
2026-12-20T07:25:04Z: `bash tests/run.sh publish` and `onboard-ledger` against the review-1 code: each run gave exit 1; 14 of the 15 new cases failed, each reproducing its finding (s07 after its second remote was given a `main`, so the fetch succeeds and `feat/y` lands there); `publish/s16-value-never-run-when-used` was a guard already true. `publish/s04` was strengthened (R12) and passed before and after.

### RED for amendment 3
2026-12-20T07:49:56Z: `bash tests/run.sh publish` and `onboard-ledger` against the amendment-1 code: each run gave exit 1. The 6 new cases failed (m06 not-on-base, s20 branch = base, s21 branch already on the remote, s22 relative `REPO_URL`, r04 `resolve` without a SHA; s19 only because the test step still existed, since that run set no `EXPECT_FIXTURES`), and m01–m05 failed because `--into` did not exist yet. s08, s09 and s17 were removed: they tested the local test and gate steps that amendment 3 takes out.

### GREEN
The evidence file's BASELINE / RED / GREEN section holds the counts and times of each run.

## Test plan

Test plan: N/A — gate fixtures only, no product tests (the kit's tests are `tests/fixtures/**`, run by `tests/run.sh`)

Fixtures (CON-6), as built (after amendment 5; 26 new cases):
- **branch mode** `publish/b01`–`b10`: good branch, orphan, moved base, changed, missing and extra file, attribution trailer, bad arguments, `--tree` that isn't a tree ID, more attribution forms.
- **merged mode** `publish/m01`–`m07`: matching merge, tree differs, wrong second parent, attribution, squash merge, not on base, the tip of `--into` said so.
- **follow-ups** `review/c33`–`c36`; `onboard-ledger/r01`–`r05`.

## Impact map

| Path | Change | Status |
|---|---|---|
| `scripts/publish-verify.sh` | branch and merged checks | new |
| `scripts/harness_publish.py` | tree and blob comparison, attribution scan | new |
| `scripts/harness_review.py` | REV-0001, REV-0002 | [GROUNDED] |
| `scripts/harness_findings.py` | `resolve` | [GROUNDED] |
| `tests/fixtures/publish/**` | fixtures | new |
| `tests/fixtures/review/**` | follow-up fixtures | [GROUNDED] |
| `tests/fixtures/onboard-ledger/**` | `resolve` fixtures | [GROUNDED] |
| `tests/lib.sh` | publish fixture helpers | [GROUNDED] |
| `skills/harness-review/SKILL.md` | R3 wording | [GROUNDED] |
| `README.md` | publishing | [GROUNDED] |
| `AGENTS.md` | publishing step | [GROUNDED] |
| `docs/harness/evidence/KIT-WORKFLOW-003B.md` | R4 correction note | [GROUNDED] |
| `FEATURES.json` | 003C status; 003B moved out | [GROUNDED] |
| `FEATURES.archive.json` | 003B PASS | [GROUNDED] |
| `docs/harness/STATE.md` | current contract (bookkeeping) | [GROUNDED] |
| `docs/harness/contracts/KIT-WORKFLOW-003C.md` | this contract | new |
| `docs/harness/evidence/KIT-WORKFLOW-003C.md` | evidence | new |
| `docs/harness/reviews/KIT-WORKFLOW-003C.md` | the fresh-context review | new |
| `docs/harness/reviews/KIT-WORKFLOW-003C-review1.md` | review 1's record, kept (amendment 1) | new |
| `docs/harness/reviews/KIT-WORKFLOW-003C-review2.md` | review 2's record, kept (amendment 3) | new |
| `docs/harness/reviews/KIT-WORKFLOW-003C-review3.md` | review 3's record, kept (amendment 4) | new |
| `docs/harness/reviews/KIT-WORKFLOW-003C-review4.md` | review 4's record, kept (amendment 5) | new |

## Success criteria

```criteria
AC-1 | slice: ERD-KIT-027#5 | traces: AC-15, R-1 | observable: publish-verify.sh --branch passes a branch whose tree matches; an orphan branch fails with "no common history"; a branch whose base moved fails; a blob mismatch, a missing file and an extra file each fail naming the file
AC-2 | slice: ERD-KIT-027#5 | traces: AC-15, CON-9 | observable: a commit with an attribution trailer (Co-Authored-By, Assisted-by, Generated with Claude, noreply@anthropic.com) in base..branch fails publish-verify in both modes
AC-3 | slice: ERD-KIT-027#5 | traces: AC-15, R-9 | observable: publish-verify.sh --merged passes a merge whose tree equals the tested tree and fails one whose tree differs, whose second parent isn't the branch head, or that isn't on the base; it prints the change's author
AC-5 | slice: ERD-KIT-027#5 | traces: AC-15, R-1, R-9, CON-11 | observable: check 26 reads findings tables with bold or annotated headers; a file renamed into evidence under a PASS contract fails; harness_findings.py resolve appends a fixed event (full SHA) and check 25 passes; an unknown, already-fixed or SHA-less resolve is refused
AC-6 | slice: ERD-KIT-027#5 | traces: AC-15, CON-4, CON-6 | observable: bash tests/run.sh green under sh, dash, bash --posix and a symlinked TMPDIR; shellcheck clean; the runner self-test exits 1 (the strict gate with this slice's review is enforced by check 26 and CI at merge, not recorded here: amendment 3)
```

## Quality gates (tick or N/A)

- [x] Falsifiable success criteria (fixture and script results)
- [x] BASELINE before the change; RED before EXECUTE (check 8)
- [ ] Portability: macOS `sh` (F7, F11): no bash 3.2 run before merge; the fixtures-macos CI job on the PR is the check (amendment 4)

## Edge cases / failure modes

- A squash merge instead of a merge commit: `--merged` compares the squash commit's tree and reports it has one parent; it passes on the tree and says so.
- Line-ending conversion on a Windows machine (`core.autocrlf`): shows as a blob mismatch on every text file, named.
- A PR rebased by GitHub's "update branch" button: its tree changes, so `--merged` fails against the tested tree. That's intended: what merged wasn't what was tested.
- `publish.env` values with spaces: quoted; the script sources nothing it doesn't validate (only `KEY=value` lines with known keys).

## Threat model

`publish-verify.sh` compares git objects, which can't be faked without the hash changing: a matching tree hash means byte-identical content. It can't tell whether the tested tree was right, which is the gate's and the reviewer's job; only that nothing changed on the way. `publish.env` is executor-written data: `publish-patch.sh` reads known keys only and never evaluates the file as shell.

## Blocking questions (gates)

1. Approve this contract with D1–D4 as proposed (or the alternatives).
2. Confirm branch `feat/kit-027-s5-publish-verify`.

## FEATURES.json entry

`KIT-WORKFLOW-003C`, verify `bash tests/run.sh publish`, FAIL → PENDING_REVIEW by the executor when green and freshly reviewed. PASS is David's.

## Amendments

| Date | Change | Reason | Approved by |
|---|---|---|---|
| 2026-12-20 | **Amendment 1 (review 1, verdict changes):** fix all 13 findings test-first. `publish-patch.sh`: the clone's push URL is disabled until the `y` and the remote's refs are compared before the prompt (R2); `WORKDIR` must be absent, empty or a clone this script made, marked inside `.git`, with `origin` equal to `REPO_URL` (R1, R4); `EXPECT_TREE`/`--tree` must be a 40-hex tree ID, branch names pass `git check-ref-format` and can't start with `-`, explicit refspecs, a repeated key is refused, `EXPECT_BASE` short or full (R3, R5, R13); the PR title, body and commit message pass the attribution check (R9); post-merge command printed with the script's real path, step 10 fetches base too (R11); `GATE_ARGS` split with globbing off, CR stripped (R13); `resolve` refuses an already-fixed ID (R13); s04 strengthened (R12); docs and contract wording corrected (R10); evidence names the ledger commit, AC-6 stays Pending until each part runs, rows carry the commit under test (R6, R8). WILL 4's handoff item moves out of scope: `HANDOFF-PROMPT.md` is outside the repo (R7), updated there. Then a second fresh-context review | Review 1 | David, 2026-12-20 ("proceed") |
| 2026-12-20 | **Amendment 2:** AC-6 keeps only what can run before a PR exists (four-way suite, shellcheck, self-test; amendment 3 then moved the strict gate with the review to check 26 and CI at merge). The fixtures-macos CI job, publishing with `publish-patch.sh` and `publish-verify.sh --merged` move to the post-merge checks David sees before PASS, logged in the evidence when they run. The gate accepts only Pass, Fail or Waived, so a criterion that can only be met after merge could only be marked Pass early, which is review 1's R8 | Amendment 1's "AC-6 stays Pending" can't be recorded | David, 2026-12-20 ("proceed with defaults") |
| 2026-12-20 | **Amendment 3 (review 2, verdict changes; option A):** `publish-patch.sh` runs **no code from the patch**: the local test and gate steps and the `EXPECT_FIXTURES`/`GATE_ARGS` keys go, because code run with the human's credentials can push anywhere they reach, so no check inside the script can make "nothing is pushed before y" true (R1, R2a). The tests and gate run in the executor's workspace before the patch is delivered and in CI on the PR before merge. Also: push the verified commit by URL, `<sha>:refs/heads/<branch>` (R2b); a relative `REPO_URL` is made absolute and the remote listing fails closed (R3); refuse `BRANCH` = `BASE_BRANCH` and a branch that already exists on the remote (R4); `--merged` needs `--into <base>` and the commit must be on it (R6; a rebase of several commits is checked on the tree and the merged commit, the branch's commits having been checked before the push); `mktemp` (R7); `resolve` requires a commit SHA (R8); AC-6 and the GREEN record state only what has run (R5). Slice 6 (KIT-WORKFLOW-003D) deferred to v2.8; slice 8 kept lean (no F16) | Review 2 | David, 2026-12-20 ("proceed with defaults") |
| 2026-12-20 | **Amendment 4 (review 3, verdict changes):** every Python call in `publish-patch.sh` and `publish-verify.sh` runs with `-I`, so a module in the caller's folder or a PYTHON* variable can't run (R1, a planted `hashlib.py` fixture first); `--merged` that names the tip of `--into` says so (R2); `PATCH`, `MESSAGE_FILE` and `BODY_FILE` inside `WORKDIR` are refused (R3); `resolve` stores the full SHA (R4); test-plan list, amendment-2 title and the macOS box corrected (R5); the evidence records the tested commit's tree (R6). Logged for v2.8, not fixed here: the gate's own Python calls get the same `-I` review | Review 3 | David, 2026-12-20 ("yes") |
| 2026-12-20 | **Amendment 5 (review 4, verdict changes; option A):** `scripts/publish-patch.sh` is removed from v2.7 with its fixtures (s01–s24), its `pp_repo` helper and `harness_publish.py --scan`; AC-4 (its criterion) goes. Four reviews each found a new way for code to run before the human's `y` (the patch's tests, a URL push, a module in the caller's folder, the script's own copy and git hooks); the ERD's done signal (AC-15) needs only `publish-verify.sh`, which held up. Publishing goes back to per-slice scripts that run `publish-verify.sh --branch` before the prompt. The REV-0001/0002 `fixed` events are taken out of this branch and recorded in slice 8 against the merged commit (R4). Also: attribution regex adds `Assisted-by:` and `noreply@anthropic.com` (R8), docstring and counts corrected (R7, R8). Review 4's R1–R3, R5, R6 and the publish-patch parts of R8 are logged for the v2.8 design | Review 4 | David, 2026-12-20 ("option A") |
