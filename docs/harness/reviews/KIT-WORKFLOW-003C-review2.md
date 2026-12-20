# REVIEW — KIT-WORKFLOW-003C

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5)
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ff00f03036773a5c5837ecb96fb4bee4f6f9de4b
- **Reviewed tree:** a00cc93b2f09efae1625151b17bd97a00d144648
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | High | Review 1's R2 is not fixed: the patch's code can still push before the `y`, and nothing catches it. `scripts/publish-patch.sh` only sets origin's push URL to `no-push://…` and compares `git ls-remote --heads` before and after. Code run in step 5 or 7 can push to the fetch URL by name, or set the push URL back, push, and restore it. Either way, anything outside `refs/heads/` (tags, notes) and any branch that is pushed and then deleted (which on GitHub still fires CI and webhooks) goes unseen. Step 8 still prints "the remote's branches are as they were" and the dry run exits 0. Repro `scratch/e1.sh`: a patched `tests/run.sh` pushes `refs/tags/sneaky-tag`, pushes and then deletes `refs/heads/transient`, and pushes `refs/notes/sneaky` through a restored origin. With `NO_PUSH=1` the result is `rc=0`, and the remote then holds `refs/tags/sneaky-tag` and `refs/notes/sneaky`. Three statements are false: the header ("What it guarantees: nothing is pushed through the clone's origin until you answer y"), the claim that a push by URL "is caught … if it pushed to REPO_URL", and the evidence for AC-4 ("the patch's own code can't push through origin before y (s08)") | open |
| R2 | Medium | The push after the `y` goes through a clone that the patch's code was free to change. (a) `url.<x>.insteadOf` set by the code redirects the push and the fetch-back. Repro `scratch/e5.sh`: the prompt says "Push feat/y to …/origin.git", but `feat/y` lands only in `evil.git`. The script still prints "ok: pushed; the remote branch is exactly the tested tree" and exits 0, so this is review 1's R4 back by another route. (b) Step 8 verifies `HEAD`, but step 9 pushes `refs/heads/$BRANCH`. Repro `scratch/e3.sh`: the gate script points `feat/y` at a commit with `evil.txt` and leaves `HEAD` detached on the good commit. Step 8 passes, the `y` pushes `evil.txt`, and the problem is caught only after the push ("The branch IS pushed") | open |
| R3 | Medium | The remote comparison fails open. `remote_refs` throws away stderr, and both calls are `$(remote_refs) \|\| true`. If `ls-remote` fails (credentials, network, a relative `REPO_URL`), `before` and `after` are both empty, so they compare equal and the "remote untouched" line prints anyway. `REPO_URL` is also the only path that is not made absolute: it is resolved against the caller's cwd for `clone`, and against `WORKDIR` after the `cd`. Repro `scratch/e2.sh`: `REPO_URL=../origin.git` and `WORKDIR=a/b/clone`, with s09's patch (pushes `sneaky2` by URL). `NO_PUSH=1` gives `rc=0` with "the remote's branches are as they were", and the remote has `refs/heads/sneaky2` | open |
| R4 | Medium | `BRANCH` equal to `BASE_BRANCH` is accepted. The commit is then pushed directly onto the base branch, which is a merge with no PR, and every check passes. Repro `scratch/e6.sh` (`BRANCH=main`): the prompt is "Push main to … and open a PR into main?", the `y` puts `src/a.ts` on origin's `main`, the post-push verify passes, and the run exits 0. This bypasses the will-NOT ("Merging … from the kit") whenever the remote has no branch protection, which the contract explicitly doesn't check. Refuse `BRANCH = BASE_BRANCH`, and push with an explicit `refs/heads/$BRANCH` that the remote must not already have | open |
| R5 | Medium | Evidence states results before they ran, which is review 1's R8 again. The AC-6 row in `docs/harness/evidence/KIT-WORKFLOW-003C.md` is **Pass** with exit 0, but its observable includes "the strict gate … green with this slice's fresh-context review", and the row itself says "The strict gate's result with review 2 is added when it runs". The approved amendment 1 says "AC-6 stays Pending until each part runs". The row's note relies on amendment 2, which the contract honestly marks "Proposed; awaiting David", but even amendment 2 keeps the strict gate in AC-6. The exit column also says 0 for a set that includes the self-test, which must exit 1. The contract's GREEN section is still a promise ("Recorded in the evidence file once the four-way run has finished") after that run is done. And AC-4's key result overclaims s08 and s09 (see R1) | open |
| R6 | Low | `--merged` accepts any commit with one parent whose tree matches, including one that was never merged. Repro: in the c0 clone, `sh publish-verify.sh --merged HEAD --tree <tree>` on the unmerged `feat/y` commit prints "publish-verify: ok". It doesn't check that the commit is reachable from the base. For a rebase merge of more than one commit, `parents[0]..m` covers only the last commit, so attribution and the author in earlier commits aren't checked (`scripts/harness_publish.py` `merged_mode`) | open |
| R7 | Low | `BODY_FILE` is scanned for attribution in step 1 but read by `gh pr create` only after the patch's code has run in steps 5 and 7, so the code can change it in between (the commit message is checked again in step 8; the PR body isn't). The title temp file is a fixed, predictable `${TMPDIR:-/tmp}/publish-title.$$` that is written through any symlink; use `mktemp` (`scripts/publish-patch.sh` step 1) | open |
| R8 | Low | `harness_findings.py resolve`: the default `sha` is still `git rev-parse --short HEAD`, which is the commit before the fix (the rest of review 1's R13), and a passed `sha` isn't validated. AC-5's real-ledger half (commit f002a77, `fixed` events for REV-0001 and REV-0002) is outside the packet by design, so it rests on the executor's statement and this review could not check it | open |

## Contract compliance (§0)

Profile: `service`. The contract is approved with D1–D4. Amendment 1 has a reason and names David as approver. Amendment 2 is recorded honestly as **proposed, awaiting David**, and the criteria block was not changed to match it, so it has not been applied silently. Even so, the AC-6 evidence row depends on it (R5).

**Scope WILL**
1. `publish-verify.sh`, both modes: **Met**. I rebuilt it from the diff and reproduced a good branch passing, the orphan failing ("no common history"), a moved base failing, a `Co-Authored-By` trailer failing, a non-tree `--tree` being refused and a squash merge being checked on its tree. Merged-mode weakness: R6.
2. `publish-patch.sh` (D1): **Partial**. All steps are present in the order given, and these review 1 fixes hold: R1 (WORKDIR marker), R3, R5, R9–R13 and the straightforward case of R4. The CON-7 properties it advertises do not hold against the patch's own code (R1, R2), the remote check fails open (R3), and a direct push to the base is possible (R4).
3. Review-3 follow-ups: REV-0001 `head_cell` **Met** (from the diff; c33 and c34 exercise it). REV-0002 `--no-renames` plus the PASS line **Met** (c35, c36). R3 wording **Met**. R4 note **Met**, with rows kept and a dated note. `resolve` **Met** (r01–r03). Ledger resolution: not verifiable from the packet (R8).
4. Docs: README, AGENTS.md and SKILL are **Met**. The handoff item was moved out of scope by the approved amendment 1.

**Scope will NOT:** there is no merge or tag command and no branch-protection work, and `scripts/done/` is untouched. R4 is a path that, in effect, merges without a PR.

**Impact map vs diff:** every changed file is in the map. `findings.events.jsonl` is mapped but not in the diff; the evidence says it is in commit f002a77, which the reviewed tree leaves out by design (R8). No unmapped files.

**Success criteria**
- AC-1: **Pass**. I reproduced it.
- AC-2: **Pass** for branch mode (reproduced) and for merged mode with a merge commit. Rebase-merge gap: R6.
- AC-3: **Pass** (m01–m03, m05 as described; squash reproduced).
- AC-4: **Pass as worded**, since s01–s03 have equivalents I reproduced (the dry run reaches the stop only after verify). But the CON-7 property it traces to fails (R1, R2), and its key result overclaims (R5).
- AC-5: **Pass** for the fixture behaviour. The real ledger is unverified (R8).
- AC-6: **Untested**. The strict gate with this review has not run. The suite under the four shells, shellcheck and the self-test are claimed at 07:38:38Z; I could not rerun them because the full kit is not in the packet. `shellcheck -x` on the three rebuilt scripts is clean.

**Gate artifacts:** BASELINE 270/270. RED 0/24, plus 14 of 15 failing for amendment 1, with s16 openly called a guard. GREEN 309/309 = 270 + 39 (24 + 15), so the counts add up. Gate checks 11–15, 18, 22 and 25 and CI were not visible to this review.

## Intent

The change replaces hand-run tree and blob comparisons with `publish-verify.sh`. That script proves a branch or a merge carries exactly the tested tree, with no orphan, no moved base and no attribution. Next to it, a generic `publish-patch.sh` is driven by a data-only `publish.env`, and the human's `y` is the only gate to the remote (CON-7). The verify half is sound. The publish half now handles untrusted `publish.env` values well. It still assumes that disabling origin's push URL and comparing branch heads contains the patch's own code, and that assumption is wrong (R1, R2).

## Finding details

#### R1: pushes before the y are neither prevented nor detected

**Severity:** High

**Location:** `scripts/publish-patch.sh`, header "What it guarantees", steps 2 and 5–8 (`NOPUSH_URL`, `remote_refs`)

**Problem:** The push-URL switch only stops code that runs a plain `git push origin`. Code that pushes to the fetch URL, or that sets the push URL back and then restores it, is not stopped. The head-only comparison also misses tags, notes and branches that were pushed and then deleted. Repro `scratch/e1.sh` leaves `refs/tags/sneaky-tag` and `refs/notes/sneaky` on the remote after a `NO_PUSH=1` run that exits 0.

**Why it matters:** CON-7 is the rule this script exists to keep. The header and the evidence say it is guaranteed, so the human relies on it.

**Suggested fix:** Compare `git ls-remote` over all refs, not only `--heads`. Better still, run steps 5 and 7 in a copy that has no remote at all (for example a `git worktree` or an export, with the clone's remotes removed and restored only after the `y`). Either way, reword the header and the evidence: the patch's code can reach the network with the user's credentials, and only reading the patch protects against that.

#### R2: the push after the y uses clone state the patch's code controlled

**Severity:** Medium

**Location:** `scripts/publish-patch.sh` step 9 (`git remote set-url --push origin`, `git push … origin`), step 8 (`verify --branch HEAD`)

**Problem:** The code can rewrite the URL with `insteadOf` (e5) or move the branch away from `HEAD` (e3).

**Why it matters:** The `y` approves one target and one commit. The push can go elsewhere, and the script can still report success.

**Suggested fix:** Before step 5, record the exact commit SHA and a snapshot of `git config --local --list`, and refuse if either changed. Push `"$sha:refs/heads/$BRANCH"` to `"$REPO_URL"` with `git -c url…` neutralised, or from a fresh `GIT_CONFIG_*`-isolated invocation. Verify `refs/heads/$BRANCH` rather than `HEAD`.

#### R3: the remote comparison fails open

**Severity:** Medium

**Location:** `scripts/publish-patch.sh`, `remote_refs`, `before=`/`after=`, `abs`

**Problem / Why it matters:** An `ls-remote` that errors turns the check into "empty equals empty". Repro `scratch/e2.sh`.

**Suggested fix:** Die if `ls-remote` fails or returns nothing (the base branch must be listed). Resolve or refuse a relative `REPO_URL`.

#### R4: BRANCH may equal BASE_BRANCH

**Severity:** Medium

**Location:** `scripts/publish-patch.sh`, value checks and step 9

**Problem / Why it matters:** Repro `scratch/e6.sh`: the base branch is updated directly, with no PR or review, and the run exits 0.

**Suggested fix:** Refuse `BRANCH = BASE_BRANCH`. Before the prompt, refuse a `BRANCH` that already exists on the remote.

#### R5: AC-6 marked Pass before its parts ran

**Severity:** Medium

**Location:** `docs/harness/evidence/KIT-WORKFLOW-003C.md`, AC-6 row and AC-4 key result; contract GREEN section

**Problem / Why it matters:** This is the same class of error that review 1 (R8) and 003B's review 2 (R5) flagged. Approved amendment 1 required Pending.

**Suggested fix:** Since the gate accepts only Pass, Fail or Waived, mark AC-6 as Waived (or Fail) until the strict gate with this review has run, and get amendment 2 approved before relying on it. Fill in the contract's GREEN, give the exits per command (0 · 0 · 1 · 0), and correct the AC-4 wording.

#### R6–R8

Described in the table. R6: in merged mode, require `git merge-base --is-ancestor <commit> origin/<base>`, and for a one-parent commit take the commits to scan from the tested branch head (`--head`) when it is given. R7: check the body again just before `gh pr create`, or copy it into a private temp file in step 1; use `mktemp`. R8: require the `sha` argument (or default it to the fix commit given explicitly) and check it is hex.

## Risk assessment

**Overall risk:** High for `publish-patch.sh`; Low for `publish-verify.sh`, `harness_review.py` and `harness_findings.py`.

**Merge recommendation:** Request changes

Most of review 1's findings are fixed, and fixed well: the WORKDIR marker, tree-ID pinning, option injection, repeated keys, CRLF, globbing, attribution in the PR text and the post-merge command path all hold in my experiments. But the High (review 1's R2) is fixed only against code that pushes naively. A short script defeats it (R1). The same untrusted code can also redirect the approved push (R2). The evidence repeats the early-Pass pattern (R5).

## Testing and operational readiness

The fixtures cover the verify modes and the `publish.env` reader thoroughly. Missing cases: patch code that re-enables the push URL or pushes tags (R1); `insteadOf` and a branch moved away from `HEAD` (R2); an `ls-remote` failure or a relative `REPO_URL` (R3); `BRANCH = BASE_BRANCH` (R4); `--merged` on an unmerged commit (R6). Experiments `scratch/mk.sh` and `e1.sh`–`e6.sh` are in `/tmp/s5review2/scratch`. They use scripts rebuilt from the diff, git 2.43 and bash 5.2. I could not run bash 3.2, the full `tests/run.sh` or the strict gate, because the rest of the kit is not in the packet. `publish-verify.sh` ran under `dash`.

## Positive observations

- `harness_publish.py` is small and correct. It compares trees by ID, names each differing file with both blob IDs through `diff-tree --no-renames`, gives clear orphan and moved-base messages, refuses a non-tree `--tree`, and `rev-parse --verify` keeps option-shaped refs out.
- The `publish.env` reader is genuinely data-only: known keys only, each once, stored with `printf -v`, every value checked for its shape, git given `--` and explicit refspecs. s11 and s16 show both that values are never evaluated and that they can't become git options.
- The WORKDIR marker plus the `origin` check closes review 1's data-loss High cleanly, and there is no `rm -rf` anywhere.
- The history is honest: the 003B correction note keeps its rows, the RED arithmetic adds up, and amendment 2 is openly marked unapproved.
