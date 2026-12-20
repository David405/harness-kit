# REVIEW — KIT-WORKFLOW-003C

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5)
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ff00f03036773a5c5837ecb96fb4bee4f6f9de4b
- **Reviewed tree:** 15f4fd1fa251fb513a219f28c8bc1ef53060d954
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | High | `scripts/publish-patch.sh` step 2/3 destroys whatever `WORKDIR` names. If the path has no `.git`, it runs `rm -rf "$WORKDIR"`. If it does have `.git`, it runs `git reset --hard` and then `git clean -fdq`. Either way there is no check that the script made the folder. Repro E2: `WORKDIR=precious` (an existing folder with `notes.txt` in it) was emptied and refilled with the clone, and the run exited 0. An absolute `WORKDIR`, or one that points at David's working checkout, loses data in the same way | open |
| R2 | High | CON-7 does not hold: the patch's own code runs before the `y`, with the push URL live. Step 5 runs the patched `tests/run.sh` and step 7 runs the patched `scripts/verify-harness.sh`, both in a clone whose `origin` can be pushed to. Repro E5: a patch whose `tests/run.sh` runs `git push origin HEAD:refs/heads/sneaky` was run with `NO_PUSH=1` (a dry run), and `sneaky` appeared on the remote. The script header says "Nothing reaches the remote until you answer y" and the README says "the push only on your y". Both are false | open |
| R3 | Medium | `--tree` (and so `EXPECT_TREE`) accepts any revision, not just a tree ID. `harness_publish.py` `rev(tested,"tree")` peels refs, so `EXPECT_TREE=HEAD` compares the branch with itself and passes. Repro E1: steps 8 and 10 print "PASS tree equals the tested tree". E1b: an extra `evil` file still gives `publish-verify: ok` with `--tree feat/x`. E6: a duplicate `EXPECT_TREE=HEAD` line appended to a good `publish.env` silently overrides it, because the last key wins | open |
| R4 | Medium | A reused `WORKDIR`'s `origin` is never checked against `REPO_URL`. The prompt says "Push feat/y to <REPO_URL>", but the push goes to whatever `origin` the existing clone has. Repro E3: the prompt named `origin.git`, and `feat/y` landed in `other.git`. So the human's `y` approves one target and the script pushes to another | open |
| R5 | Medium | `publish.env` values reach git as options (no `--`, no ref validation). Repro E4: with a reused `WORKDIR`, `BASE_BRANCH=--upload-pack=touch $PWD/PWNED; git-upload-pack` made `git fetch -q origin "$BASE_BRANCH"` run the command, and `PWNED` was created. The file is never `eval`ed, but its values can still run commands, which goes against the threat model ("reads known keys only"). Fix: `git check-ref-format --branch` on BRANCH and BASE_BRANCH, refuse a leading `-`, check that SHAs and trees are hex, and use explicit refspecs | open |
| R6 | Medium | AC-5 and scope item 3 are only partly done. The diff does not touch `docs/harness/reviews/findings.events.jsonl`, so REV-0001 and REV-0002 are not resolved in the real ledger. The impact-map row is not met, and the evidence row for AC-5 marks "resolve appends a fixed event for REV-0001 and REV-0002" as Pass using only the fixture ledger in `onboard-ledger/r01` | open |
| R7 | Medium | Scope item 4 is missing: "the handoff process (6.1 and 6.5 become `publish-verify.sh` commands)" was not changed. No such file is in the diff or in the impact map, and the evidence's Docs line leaves it out | open |
| R8 | Medium | The evidence claims results before they happened. AC-6 is marked **Pass** at 07:15:47Z, but its observable includes the strict gate with `--run-verify --prove`, the fixtures-macos CI job, and publishing with `publish-patch.sh` plus `--merged`, and none of those has run (the Note admits this). The row should be Untested or Pending. Also, the contract's GREEN section is a promise ("Filled in from the four-way run") with no counts, and every row's SHA is the base `ff00f03` rather than the tree under test, which is the same pattern R4 corrects for 003B | open |
| R9 | Medium | CON-9 is not checked on the PR itself. `TITLE` and `BODY_FILE` go to `gh pr create` without passing through the attribution regex, so a body containing "Generated with Claude Code" is published. Branch mode scans only commit messages (`scripts/publish-patch.sh` step 9, `harness_publish.py attribution`) | open |
| R10 | Low | Docs and contract drift. The README says "Neither script merges, tags or calls a GitHub API itself", but `publish-patch.sh` calls `gh pr create`. The contract's will-NOT ("any GitHub API call") contradicts its own WILL 2.11 ("open the PR"). The `publish.env` keys also differ from the contract: it names `BODY`/`MESSAGE_*`, the code uses `BODY_FILE`/`MESSAGE_FILE`, and the code adds `REPO_URL`, `WORKDIR`, `EXPECT_FIXTURES` and `COMPARE_URL` | open |
| R11 | Low | The printed post-merge command is `sh scripts/publish-verify.sh ...` "from WORKDIR". A consumer repo has no `scripts/publish-verify.sh` (the s05 fixture clone has none either), so the command should print `$here/publish-verify.sh`. Also, step 10 fetches only `$BRANCH`, so its "base has moved" check reuses the `origin/$BASE_BRANCH` from before the push and can't catch a move during the push | open |
| R12 | Low | The s04 fixture is weak. Its `cmd` ends in `exit 1`, so `exit=1` always holds, which is the same defect the log says was fixed in b08. Also, the `$(touch ../pwned)` value is in `TITLE`, which is only used after the push, and the run dies at line 15 before getting there. So the test shows the reader doesn't eval, but not that a value is never run when used (R5 shows one can be) | open |
| R13 | Low | Smaller parsing issues. `EXPECT_BASE` is compared at `--short=7`, so a full SHA stops with a misleading message (E7: "main is at dae2c7a, expected dae2c7a485ed…: it moved since this was tested"). `GATE_ARGS` is word-split without `set -f`, so it also glob-expands. A trailing CR or an inline `# comment` stays in the value. `harness_findings.py resolve` doesn't refuse an ID that is already fixed, and its default `sha` is the HEAD from before the fix | open |

## Contract compliance (§0)

Profile: `service`. The contract is approved with D1–D4. The Amendments table is empty, which is consistent with the diff (no widened scope).

**Scope WILL**
1. `publish-verify.sh` branch and merged modes: **Met** as specified (orphan, moved base, per-file blob diff, attribution, merged tree, second parent, author). The weakness is R3 (`--tree` takes any revision).
2. `publish-patch.sh` (D1): **Partial**. All 11 steps exist and are in order, with verify before the prompt and after the push. But the safety properties it advertises fail: R1, R2, R4 and R5.
3. Review-3 follow-ups: REV-0001 (`head_cell`) **Met**; REV-0002 (`--no-renames`, PASS line) **Met**; R3 wording **Met**; R4 note **Met**; `resolve` command **Met**; "REV-0001 and REV-0002 are resolved by this slice" **Missing** (R6).
4. Docs: README, AGENTS.md and SKILL are **Met**; the handoff process 6.1/6.5 is **Missing** (R7).

**Scope will NOT:** there is no merge, tag or branch-protection work, and `scripts/done/` is untouched. `gh pr create` is a GitHub API call, which the will-NOT excludes but WILL 2.11 asks for (R10).

**Impact map vs diff:** every changed file is in the map. The mapped `docs/harness/reviews/findings.events.jsonl` was not changed (R6). The handoff-process file is in scope but not in the map (R7).

**Success criteria**
- AC-1: **Pass**. Fixtures b01–b06 and b08 match the observable. I rebuilt the scripts from the diff, and a good branch passes.
- AC-2: **Pass** for commit messages (b07, m04). PR title and body are not covered (R9).
- AC-3: **Pass** (m01–m03, m05).
- AC-4: **Pass** as worded (s01–s03; I reproduced a `NO_PUSH=1` dry run). But the CON-7 property it traces to fails (R2).
- AC-5: **Partial**. Header normalisation, rename handling, `resolve` and refusing an unknown ID are shown by fixtures. Resolving the real REV-0001 and REV-0002 is not done (R6).
- AC-6: **Untested**. Only the four-way suite and shellcheck are recorded. The strict gate, macOS CI and the `--merged` check of this slice have not run, yet the row says Pass (R8).

**Gate artifacts:** BASELINE 270/270 and RED (0/24, assertion-shaped, no SETUP-ERROR, and the counts add up: 18 publish + 4 review + 2 ledger) are recorded. GREEN is 294/294 in the evidence, but in the contract it is a sentence with no counts (R8). I could not rerun `tests/run.sh` because the full harness is not in the packet. I did rerun the publish-patch path with scripts rebuilt from the diff: the s02-equivalent passes.

## Intent

The goal is to replace the hand-run comparison of tree and blob IDs with two kit scripts. `publish-verify.sh` proves that a branch, or a merge, contains exactly the tree that was tested and reviewed. `publish-patch.sh` is a generic, data-driven publish path, so the executor hands over a patch and a `publish.env` instead of a bespoke script. The key assumptions are that `publish.env` is executor-written and must be treated as untrusted data, and that the human's `y` is the only gate to the remote (CON-7). The verify half meets that design. The publish half only partly does: it guards `publish.env` against `eval`, but not against option injection, a destructive `WORKDIR`, or the patch's own code pushing before the prompt.

## Finding details

#### R1: WORKDIR is deleted or reset without checking

**Severity:** High

**Location:** `scripts/publish-patch.sh`, step 2 (`rm -rf "$WORKDIR"`) and step 3 (`git reset -q --hard; git clean -fdq`)

**Problem:** `WORKDIR` comes from `publish.env` (executor-written). If the path exists without `.git`, the script deletes it recursively. If it is any git repo, the script throws away its uncommitted changes and untracked files and resets a branch. There is no confirmation, no marker showing the script made the folder, and no check that the folder is empty.

**Why it matters:** A typo or a reused name such as `WORKDIR=..`, `WORKDIR=$HOME/src/harness-kit` or `WORKDIR=/Users/david/Documents` silently destroys user data, and the run still reports success. E2 reproduces this: the folder's `notes.txt` was gone, and the script exited 0.

**Suggested fix:** Refuse a `WORKDIR` that exists unless it holds a marker file this script wrote, and its `origin` equals `REPO_URL`. Never `rm -rf` a path taken from the env file. Clone into a fresh `mktemp -d` by default.

#### R2: the patch can push before the human's y

**Severity:** High

**Location:** `scripts/publish-patch.sh`, steps 5 and 7

**Problem:** The patched `tests/run.sh` and `scripts/verify-harness.sh` run in a clone with a working `origin` and the user's credentials. E5: in a `NO_PUSH=1` dry run, a patched `tests/run.sh` pushed `refs/heads/sneaky`.

**Why it matters:** CON-7 is the kit's main safety rule, and the script header promises it outright.

**Suggested fix:** After the clone, run `git remote set-url --push origin DISABLED-until-y` (or run the tests and gate in a copy with no remote). Restore the push URL only after `y`. Or document it as an accepted limit and drop the absolute claim.

#### R3: the tested-tree argument is not pinned to an object ID

**Severity:** Medium

**Location:** `scripts/harness_publish.py` `compare_tree` / `rev`; `publish-patch.sh` key reader (duplicate keys)

**Problem:** `--tree HEAD`, `--tree feat/x` or `EXPECT_TREE=origin/feat/y` all resolve to the very tree being checked, so the comparison always passes. A later duplicate key silently replaces an earlier, correct one.

**Why it matters:** This is the central check of the slice, and one wrong value in a data file disables it without any warning.

**Suggested fix:** Require `--tree` to match `^[0-9a-f]{7,40}$` and resolve it with `^{tree}`. Refuse duplicate keys in `publish.env`.

#### R4: the push target can differ from the prompt

**Severity:** Medium

**Location:** `scripts/publish-patch.sh`, step 2 (reuse branch) and step 9 (`git push -u origin`)

**Problem / Why it matters:** E3 shows a `y` given for `origin.git` that pushed to `other.git`. A branch that goes to the wrong (possibly public) repo is a CON-7 consent failure.

**Suggested fix:** Check `git -C "$WORKDIR" remote get-url origin` against `REPO_URL`, or push to `"$REPO_URL"` explicitly.

#### R5: option injection through publish.env values

**Severity:** Medium

**Location:** `scripts/publish-patch.sh`, `git fetch -q origin "$BASE_BRANCH"`, `git clone -q "$REPO_URL" "$WORKDIR"` and other git calls

**Problem / Why it matters:** E4 ran a command through `--upload-pack`. Whether it can be exploited depends on a local or ssh origin, but it breaks the contract's claim that the values are only data.

**Suggested fix:** Validate each value by its type (ref names, hex IDs, URL schemes), refuse a leading `-`, and use `--` or explicit refspecs.

#### R6–R9

**Location and fix:** These are described in the table. R6: run `harness_findings.py resolve docs/harness REV-0001 …` and the same for REV-0002, then commit the ledger lines. R7: update the handoff process, or amend the contract with David's approval. R8: change AC-6 to Untested or Pending until those parts run, fill in the GREEN counts in the contract, and stamp the SHA column with the tested tree. R9: scan `TITLE` and `BODY_FILE` with `ATTRIBUTION` before the prompt.

## Risk assessment

**Overall risk:** High (for `publish-patch.sh`); Low (for `publish-verify.sh` and the review-3 follow-ups)

**Merge recommendation:** Request changes

The verify script and the `harness_review.py` and `harness_findings.py` changes are small, correct and well tested. `publish-patch.sh` is meant to be the human's safe publish path, but it can delete folders it didn't create (R1). It can also let the patch reach the remote before the `y`, which I showed in a dry run (R2). Two scope items and the real ledger resolution are missing, and AC-6 is marked Pass before it ran.

## Testing and operational readiness

The fixtures cover the verify modes well, including the orphan case, which was the original incident. Missing tests: an existing `WORKDIR` that isn't the script's clone; an `origin` that doesn't match `REPO_URL`; option-shaped and non-hex values; duplicate keys; patched code that pushes during steps 5 and 7; attribution in the PR body; and a run with a full-SHA `EXPECT_BASE`.

Reviewer experiments were run in `/tmp/s5review/scratch`. I rebuilt `harness_publish.py`, `publish-verify.sh` and `publish-patch.sh` from the diff. `setup.sh` builds a bare origin, a patch and a `publish.env`, with the cases labelled E1–E7 above. I could not run `bash tests/run.sh` or the strict gate, because the rest of the kit is not in the packet.

## Positive observations

- The `publish.env` reader really does not source or eval the file: known keys only, set through `printf -v`, with clear line-numbered errors.
- Tree-ID comparison, with per-file `diff-tree --no-renames` and both blob IDs, is the right primitive, and the orphan and moved-base messages tell the human exactly what to do.
- Running publish-verify again on the fetched-back remote branch, and showing a separate "the branch IS pushed" stop message, is careful.
- The RED record is honest and its arithmetic checks out. The 003B correction note keeps history intact instead of rewriting it.
