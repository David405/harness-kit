# REVIEW — KIT-WORKFLOW-003C

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5)
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ff00f03036773a5c5837ecb96fb4bee4f6f9de4b
- **Reviewed tree:** 8ded8c5884f374b6232e47c8f82d695bdbd2bc18
- **Verdict:** ship

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | Low | Some text still describes `publish-patch.sh` as current, although amendment 5 removed it. Evidence line 3 says "David runs `publish-patch.sh` to make the real commit", which is an instruction to run a script that no longer exists. In the contract: the Work-type profile lists `scripts/publish-patch.sh` as code with fixture tests; the will-NOT says "The only GitHub call is `gh pr create`, after the push", but nothing in the kit calls GitHub now; the last Edge-cases bullet is about `publish.env`; and the Threat model's last sentence says "`publish-patch.sh` reads known keys only". No shipped code, test, README, AGENTS.md or SKILL refers to it (grep of the rebuilt scripts and `tests/lib.sh`: no `publish-patch`, `pp_repo`, `--scan` or `push`). Fix: reword these present-tense lines, or mark them as superseded by amendment 5 | open |
| R2 | Low | Evidence bookkeeping is still inconsistent, though amendment 5 says "docstring and counts corrected (R7, R8)". The evidence's amendment-3 GREEN line (08:03:14Z) still reads "316/316 … (270 earlier, unchanged, plus 42 new)". 270+42 = 312, and STATE.md gives "GREEN 312/312" for the same run, so review 4's R7 count error was not fixed despite the claim. The AC-5 row's command cites `r01–r04`, but its key result relies on r05 ("stores the full SHA"). The "Tested code" line lists which files changed between `0366923` (tree `a6f893d`) and the reviewed tree, but it is still a statement rather than command output, so this packet can't confirm that the tested scripts are the reviewed ones | open |
| R3 | Low | In merged mode, `--head` is ignored without a word for a one-parent commit, and the messages say more than the check does. Repro `scratch/e1.sh` E4: a squash merge with `--head 0123456` (not the branch head) gives `publish-verify: ok`, and the INFO line still says "--head ties it to the branch". The INFO "checked on the tree only" is also inaccurate, because the merged commit's message is scanned too. For a fast-forward or rebase merge of several commits, only the last commit is scanned. E7: the first commit carries `Co-Authored-By: Claude <noreply@anthropic.com>`, and `--merged main --into main` passes. So AC-2's "fails publish-verify in both modes" holds for merge commits only (m04). Amendment 3 accepted this limit, but the output doesn't tell the human. Fix: for a one-parent commit, print that `--head` was not used, or scan `merge-base(head, into)..head` when `--head` is given, and say which commits were scanned | open |
| R4 | Low | The attribution scan reads commit messages only. A commit whose author or committer is `Claude <noreply@anthropic.com>` and has no trailer passes branch mode (E5: `git commit --amend --author="Claude <noreply@anthropic.com>"`, then `publish-verify: ok`). Branch mode doesn't print authors at all, and merged mode prints them as INFO only. CON-9 is about attribution, and an author identity is the most visible form of it. Fix: run the same regex over `%an <%ae>` and `%cn <%ce>` in both modes, or print the authors in branch mode too | open |
| R5 | Low | Argument handling is loose (`scripts/harness_publish.py` `main`, `compare_tree`). A repeated option silently takes the last value (E2: `--tree 000…0 --tree <good>` passes). Options that belong to the other mode are accepted and ignored (E3: `--head deadbeef` in branch mode passes). Running the script through a symlink fails with `python3: can't open file '…/harness_publish.py'` and exit 2, the usage code (E11). `TREE_ID` accepts only 40 hex characters, so a SHA-256 repository always fails (it fails closed). A change that only touches a file's mode is reported as "file differs … (tested cc798ff, got cc798ff)" (E10). None of these lets a wrong tree pass. Fix: refuse repeated and foreign options, show the mode change, and resolve `$0` through links, as AGENTS.md's portability rule asks | open |
| R6 | Low | The documented publishing step can end up with the verifier checking itself. AGENTS.md and the README have the per-slice script run `scripts/publish-verify.sh --branch` before its prompt, but they don't say which copy. If the script runs it from the clone after applying the patch, `publish-verify.sh` and `harness_publish.py` come from the tree being verified. That is the case for this slice, which adds them, and for any later patch that edits them. This is the same accepted limit as the gate's self-edit (SKILL text added here), but it isn't stated for publishing. Fix: say to run the verifier from a trusted checkout (base's copy, or the kit's installed copy), not from the branch under test | open |

## Contract compliance (§0)

Profile: `service`. Contract `docs/harness/contracts/KIT-WORKFLOW-003C.md` is approved with D1–D4 (David, "proceed"). It has five amendments, each with a reason and David as the named approver. Amendment 5 (option A) removed `publish-patch.sh`, its fixtures, `pp_repo`, `--scan` and AC-4. I confirmed that none of them is left in the shipped code, the tests, the README, AGENTS.md or the SKILL. A few contract and evidence sentences still mention it (R1). There is no tool attribution in the contract, the evidence, the docs or the FEATURES notes.

**Scope WILL**
1. `publish-verify.sh`, branch mode: **Met**. Orphan, moved base, tree by ID with each changed file named with both blob IDs, missing and extra files, and attribution. Merged mode: **Met**. On base, tree, second parent, attribution, author. The squash and fast-forward messages are weak (R3).
2. `publish-patch.sh`: removed by amendment 5. **Met** (removed). Nothing of it remains in the code.
3. Review-3 follow-ups: REV-0001 `head_cell` is **Met**; I checked the regex: bold, backticks, a trailing parenthetical, `Sev` and `State`. REV-0002 `--no-renames` is **Met**; I confirmed `git diff --no-renames --name-only` lists the old path of a file moved into `evidence/`, even with `diff.renames=copies`. The PASS-at-base bookkeeping PASS line is **Met** (c36). R3 wording is **Met** (SKILL). The R4 note is **Met**: dated, rows kept. `resolve` is **Met**: required SHA, resolved to the full SHA, refuses an unknown or already-fixed ID. Recording the real REV-0001/0002 events is moved to slice 8 by amendment 5, and the diff rightly doesn't touch the ledger.
4. Docs (README, AGENTS.md publishing step, SKILL): **Met**. R6 covers a missing caveat.

**Scope will NOT:** **Met.** No merge, tag or branch-protection code, and nothing in the kit pushes or calls GitHub (CON-7). `scripts/done/` is untouched. The FEATURES notes for 003D and KIT-RELEASE-027 come from amendment 3 and review 4's R7.

**Impact map vs diff:** **Met.** Every changed file is mapped. The `findings.events.jsonl` row was dropped from the map with amendment 5, and the file is not in the diff. The only mapped file missing from the diff is this review record.

**Success criteria**
- AC-1: **Pass.** I rebuilt `harness_publish.py`, `publish-verify.sh` and the `pv_repo`/`pv_merge` helpers from the diff, with my own stand-in for `mkrepo`. All 17 publish fixtures (b01–b10, m01–m07) pass under `sh` (dash) with git 2.43 and Python 3.13 (`scratch/run.sh`: pass=17 fail=0).
- AC-2: **Pass** as worded for branch mode (b07, b10) and for merge commits (m04). For fast-forward and rebase merges, merged mode doesn't cover the earlier commits (R3); that limit was accepted by amendment 3.
- AC-3: **Pass** (m01–m07 reproduced).
- AC-5: **Pass** from the fixtures as read. I could not run c33–c36 or r01–r05, because `harness_review.py`, `harness_findings.py` and `tests/lib.sh` are only partly in the packet. I checked the changed logic directly.
- AC-6: **Pass on the evidence** (296/296 four ways, shellcheck, self-test exit 1 at 14:07:21Z, commit 0366923). I could not rerun the full suite, because the base kit is not in the packet. `shellcheck` on the rebuilt `publish-verify.sh` is clean. bash 3.2 was not run; the contract says so honestly (unticked box, amendment 4) and leaves it to the fixtures-macos CI job.

**Gate artifacts:** BASELINE 270/270. RED 0/24 at base, then a RED for each amendment (b10 for amendment 5). GREEN 296 = 270 + 26 (b01–b10, m01–m07, c33–c36, r01–r05 = 26), which adds up. The historical amendment-3 count is wrong (R2). The evidence leaves the strict gate with this review, CI and `--merged` to be logged when they run; nothing is claimed early.

**Prior reviews' findings that still apply, checked myself:** review 3 R1 / amendment 4: `python3 -I -B` holds. A `re.py` and a `subprocess.py` in the cwd, plus `PYTHONPATH` and `PYTHONSTARTUP` modules, never ran (E8). Review 1 R3: a ref as `--tree` is refused (b09), and so is a blob ID (E14). Review 2 R6: a commit that is not on base fails (m06). Review 3 R2: the m07 INFO line is present. Review 4 R8: the docstring is fixed, the `--merged` usage shows `--into`, and the regex has `Assisted-by:` and `noreply@anthropic.com` (b10). Review 4 R7: FEATURES now says slice 8, but the count is still wrong (R2). Review 4 R4: the local-SHA ledger events were removed. Option-shaped refs (`--base --output=…`, `--branch --all`) are refused as "not a commit" and write nothing (E1). Empty arguments are refused (E9). An octopus merge fails (E15).

## Intent

The slice makes "what merges is what was tested" checkable from git object IDs, before the PR (`--branch`) and after the merge (`--merged`), in place of a hand-run blob comparison. It also fixes REV-0001/0002 in the gate and adds `resolve` to the findings ledger. After four reviews, amendment 5 took the generic publisher out, which leaves a read-only verifier that never pushes. The key assumption is that the `--tree` the human passes is the tested tree, as the executor reports it. The threat model states that limit openly.

## Finding details

#### R1: stale references to the removed publisher

**Severity:** Low

**Location:** `docs/harness/evidence/KIT-WORKFLOW-003C.md`, line 3; `docs/harness/contracts/KIT-WORKFLOW-003C.md`: Work-type profile, will-NOT bullet 1, last Edge-cases bullet, Threat model

**Problem:** These lines describe `publish-patch.sh`, `publish.env` and `gh pr create` as part of this release.

**Why it matters:** A reader following the evidence would look for a script that isn't there. The contract's threat model and will-NOT also describe behaviour that the kit no longer has.

**Suggested fix:** Reword the present-tense lines, or mark each one "(superseded by amendment 5)".

#### R2: evidence counts and the tested-tree claim

**Severity:** Low

**Location:** `docs/harness/evidence/KIT-WORKFLOW-003C.md`, the 08:03:14Z GREEN line, the AC-5 row and the "Tested code" line; `docs/harness/STATE.md`

**Problem:** The 08:03 line reports 316 for a run that STATE.md records as 312, and the sum given beside it is 312. Amendment 5 says the counts were corrected.

**Why it matters:** The evidence claims a fix that was not made, and the record no longer matches itself.

**Suggested fix:** Add a dated correction to 312. Cite r05 in the AC-5 command. Paste the `git diff --stat 0366923 <reviewed commit>` output.

#### R3: merged mode on one-parent commits

**Severity:** Low

**Location:** `scripts/harness_publish.py` `merged_mode`

**Problem:** With one parent, `--head` is never read, while the INFO line says it ties the commit to the branch. Only the last commit's message is scanned.

**Why it matters:** The human is told that more was checked than actually was. An attribution trailer in an earlier commit of a fast-forward or rebase merge lands on base with `publish-verify: ok`, unless branch mode was run before.

**Suggested fix:** When `--head` is given, scan `git log <into-before-merge or merge-base>..<head>`, or at least print "`--head` not used for a one-parent commit; earlier commits not scanned".

#### R4: author identity not scanned

**Severity:** Low

**Location:** `scripts/harness_publish.py` `attribution`

**Problem / Why it matters:** E5 shows a Claude-authored commit passing branch mode. CON-9 is about attribution in general, not only in trailers.

**Suggested fix:** Apply `ATTRIBUTION` to the author and committer identities too.

#### R5: argument handling

**Severity:** Low

**Location:** `scripts/harness_publish.py` `main`, `compare_tree`; `scripts/publish-verify.sh` `here=`

**Problem / Why it matters:** A repeated option takes the last value without warning, and the other mode's options are accepted and ignored. Running through a symlink fails with a confusing error. A mode-only change prints identical blob IDs. None of this can make a mismatch pass.

**Suggested fix:** Refuse repeated and foreign options, print the modes when they differ, and resolve `$0` through links.

#### R6: which copy of the verifier the publish script runs

**Severity:** Low

**Location:** `AGENTS.md` (Publishing), `README.md` (publishing paragraph)

**Problem / Why it matters:** If the verifier comes from the branch it checks, a change to the verifier checks itself.

**Suggested fix:** State that the publish script runs the verifier from a trusted checkout, and record it as an accepted limit for the slice that introduces it.

## Risk assessment

**Overall risk:** Low

**Merge recommendation:** Approve with minor changes

Everything that ships is read-only: a POSIX wrapper that `exec`s an isolated Python helper, which compares trees by ID and fails closed on every bad input I tried. Those inputs were option-shaped refs, empty values, refs and blobs given as the tree, planted modules, an octopus merge and an unmerged commit. Nothing in the kit pushes, so CON-7 holds. I could not make a wrong tree pass in either mode. The remaining findings are about the clarity of the output, attribution coverage of identities and fast-forward or rebase merges, and stale or inconsistent text in the contract and evidence. None of them lets wrong or unreviewed work merge.

## Testing and operational readiness

The publish fixtures are focused, and each asserts its specific line. All 17 pass in my rebuild under dash. Missing cases: a one-parent merge with a wrong `--head` (R3), a fast-forward merge whose earlier commit has attribution (R3), a Claude author identity (R4), and repeated options (R5). My experiments are in `/tmp/s5review5/scratch`: `extract.py` rebuilds the new files from the diff, `run.sh` is a minimal fixture runner, and `e1.sh` and `e2.sh` run E1–E15. I could not run bash 3.2, the full `tests/run.sh`, the review and onboard-ledger groups, or the strict gate. CI's fixtures-macos job and the post-merge `--merged` check remain the human's checks, as amendments 2–4 record.

## Positive observations

- Amendment 5 was the right call. It ships the part that held up through five reviews, and the four earlier records are kept as design input instead of being rewritten.
- `harness_publish.py` is small and auditable. It compares trees by ID only, insists on a 40-hex tree object, runs `rev-parse --verify` before any other git call, and uses `--no-renames` so every changed path is named.
- `-I -B` on the only interpreter call closes the cwd and environment module-loading route. E8 confirms it.
- The 003B correction note and this slice's log are candid about earlier misses, and the evidence leaves post-merge checks to be logged when they run instead of claiming them early.
