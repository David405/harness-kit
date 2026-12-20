# REVIEW — KIT-WORKFLOW-003C

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5)
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ff00f03036773a5c5837ecb96fb4bee4f6f9de4b
- **Reviewed tree:** 2bae912244b2ac85390843055442b8fed6959c7b
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | High | CON-7 still breaks, this time through the caller's working directory and not the patch. In `scripts/publish-patch.sh` step 1, the checksum runs `python3 -c "import hashlib,sys;..."` before any `cd`. With `-c`, Python puts the current directory first on `sys.path`, so a `hashlib.py` in the folder David runs from is imported and run with his git credentials. The executor's delivery is a folder (patch, `publish.env`, message and body files), and running from inside it is the natural thing to do. Repro `scratch/e1`: a `hashlib.py` placed beside `publish.env` runs `git push … main:refs/heads/sneaky-from-hashlib`. `NO_PUSH=1 bash publish-patch.sh publish.env` then exits `rc=0`, and `git ls-remote origin.git` shows `refs/heads/sneaky-from-hashlib`. The script header's "With nothing from the patch running, nothing is pushed until you answer y" is false. Fix: `python3 -I -c …` (or compute the checksum in `harness_publish.py`, which runs by path), plus a fixture with a planted `hashlib.py` | open |
| R2 | Low | The on-base guard in `--merged` (review 2's R6, fixture m06) is empty in the very form the script tells David to run. `publish-patch.sh` prints `--merged origin/<base> --into origin/<base>`, and "X is on X" always passes. Repro: in an unmerged clone, `dash publish-verify.sh --merged HEAD --into HEAD --tree <tree>` prints `PASS  HEAD is on HEAD … publish-verify: ok`. The printed flow is still safe, because it checks the real tip of base. The guard helps only when the caller passes a different commit, and nothing says so. Refuse `--merged` equal to `--into`, or print the PR's merge commit instead | open |
| R3 | Low | `BODY_FILE`, `MESSAGE_FILE` and `PATCH` may point inside a reused `WORKDIR`. Step 1 scans the body, and then step 3's `git clean -fdq` deletes it if it is untracked. Repro `scratch/e4`: with `BODY_FILE=clone/body.md` the run passes and `clone/body.md` is gone, so `gh pr create --body-file` fails only after the push. If the body file is tracked, the patch can replace it after the scan, and the PR then carries text that was never checked for attribution (CON-9). Refuse paths under `WORKDIR`, or copy the title and body to `mktemp` files in step 1 and pass those copies to `gh` | open |
| R4 | Low | `harness_findings.py resolve` accepts any commit-ish and stores the literal string. `rev-parse --verify "$sha^{commit}"` accepts `HEAD`, `main` or `HEAD~1`, and `e.update(sha=sha)` writes that text to the ledger. So the ledger can still record "HEAD", the ambiguity review 2's R8 asked to remove. Store the resolved full SHA (`git rev-parse --verify <sha>^{commit}`) | open |
| R5 | Low | Contract and doc drift. (a) The contract's Test plan, "Fixtures … as built", lists 20 of the 42 new cases: b09, m06, s06–s22, r03 and r04 are missing. (b) The Amendments row for amendment 2 is still titled "(proposed)", though it was approved, and its text keeps "strict gate with the review" in AC-6, which amendment 3 and the AC-6 wording removed. (c) The quality gate "[x] Portability: macOS `sh`" is ticked, but no bash 3.2 run is recorded: the four-way suite ran on Linux, where `sh` is dash, and the macOS CI job was moved to after the merge (amendment 2). By reading, I found no construct that fails on bash 3.2 (`printf -v`, `${!k}`, `<<<`, `$'\r'`, `PIPESTATUS`), but I could not run it | open |
| R6 | Low | Traceability of the evidence to the reviewed code. Every evidence row names commit `3b2bc7a`, but the packet names tree `2bae912`, and nothing records `3b2bc7a`'s tree, so a reader cannot tell whether the tested code is the reviewed code. This is the same gap the slice closes for publishing. The AC-5 claim about the real ledger (commit f002a77, `fixed` events for REV-0001 and REV-0002) is still outside the packet. If those events were recorded before amendment 3, they carry the old default SHA (the commit before the fix, review 2's R8), and `resolve` now refuses to record them again | open |

## Contract compliance (§0)

Profile: `service`. The contract is approved with D1–D4. Amendments 1 and 3 each have a reason and name David as approver. Amendment 2 is approved but still labelled "proposed" (R5). Amendment 3 also widens scope beyond this slice: it defers 003D and keeps the release lean, through FEATURES.json notes only. That is approved and recorded.

**Scope WILL**
1. `publish-verify.sh`, branch and merged modes: **Met**. I rebuilt it from the diff. A good branch passes; option-shaped refs (`--branch --all`, `--base --output=…`) are refused as "not a commit" and write nothing; `--tree` must be a tree ID; a real `--no-ff` merge passes on its tree and second parent and prints the author. It also runs under `dash`. One weakness: R2.
2. `publish-patch.sh` (D1): **Partial**. All 7 steps are present, in order. Verify runs on the exact SHA before the prompt, that SHA is pushed by URL, the pushed branch is verified again, and a second run is refused because "feat/y already exists". The patch is never run: `git apply` refuses `.git/hooks/pre-commit` ("invalid path") and refuses a write through a symlink ("beyond a symbolic link") (`scratch/e3`, `e3b`). A cwd-shadowed module still runs code before the `y` (R1).
3. Review-3 follow-ups: REV-0001 `head_cell` **Met** (from the diff, c33 and c34). REV-0002 `--no-renames` plus the PASS line **Met** (c35, c36). R3 wording **Met**. R4 note **Met**. `resolve` **Met**, with a nit (R4). The real-ledger resolution can't be verified from the packet (R6).
4. Docs: README, AGENTS.md and SKILL are **Met**. The handoff item was moved out of scope by amendment 1.

**Scope will NOT:** there is no merge or tag command, and branch protection is untouched. `gh pr create` is the only GitHub call, and it comes after the `y`. `BRANCH` = `BASE_BRANCH` is refused (s20).

**Impact map vs diff:** every changed file is mapped. `findings.events.jsonl` is mapped but left out of the packet by design (R6).

**Prior findings, checked myself:** review 1's R1, R3, R4, R5 and R9–R13 hold in my experiments. Its R2 is superseded by option A. Review 2's R1 is fixed for the patch's own code, but R1 above is a new path to the same effect. Review 2's R2 (push the verified SHA by URL), R3 (an absolute `REPO_URL`; `ls-remote` fails closed) and R4 (s20, s21) are fixed. Its R6 is only partly fixed (R2 above). Its R7 is fixed except for R3 above, and its R8 except for R4 above.

**Success criteria**
- AC-1: **Pass**: the fixtures as described, and good and orphan branches reproduced.
- AC-2: **Pass**.
- AC-3: **Pass**. I reproduced a merge commit; the guard is empty in the printed form (R2).
- AC-4: **Fail** on "it runs no code": the patch's code never runs, but step 1 imports from the caller's cwd (R1). The checksum stop, the NO_PUSH stop and verify before the prompt are reproduced.
- AC-5: **Pass** for the fixture behaviour; the real ledger is unverified (R6).
- AC-6: the four-way suite, shellcheck and the self-test are claimed at 08:03:14Z. I could not rerun the full suite, because the base kit is not in the packet. `shellcheck -x` on the rebuilt scripts is clean. bash 3.2 is not run (R5).

**Gate artifacts:** BASELINE 270/270. RED 0/24, then 14 of 15, then 6 new failing. GREEN 312 = 270 + 24 + 15 + 6 − 3, so the counts add up.

## Intent

The goal is to replace hand-run tree comparisons with `publish-verify.sh` (branch: orphan, moved base, per-file blob diff, attribution; merged: on base, tree, second parent, author). Next to it, a data-driven `publish-patch.sh` publishes a delivered patch with the human's `y` as the only gate to the remote. Option A rests on the assumption that nothing the executor delivered executes on David's machine. That assumption holds for the patch and for `publish.env`. It does not hold for other files in the delivery folder, because Python resolves `-c` imports from the cwd (R1).

## Finding details

#### R1: a module beside publish.env runs before the y

**Severity:** High

**Location:** `scripts/publish-patch.sh`, step 1, `got=$(python3 -c "import hashlib,sys;…" "$PATCH")`

**Problem:** `python3 -c` puts `''` (the cwd) first on `sys.path`. At step 1 the cwd is wherever David launched the script, typically the delivered folder. A `hashlib.py` there is executed. Repro `/tmp/s5review3/scratch/e1` (`mk.sh` plus a planted `hashlib.py`): the dry run exits 0, and a new branch exists on the remote.

**Why it matters:** CON-7 is the reason option A exists. Amendment 3 removed every patch-code step because executor-supplied code with David's credentials "could push anywhere". This is the same capability by a different file.

**Suggested fix:** Use `python3 -I -c` (isolated: no cwd, no user site, no `PYTHON*` env). Or move the checksum into `harness_publish.py`, which runs by path. Add a fixture that plants `hashlib.py` in the cwd. Audit the remaining interpreter calls: `python3 -B "$here/…"` and `sh "$here/…"` are safe because they run by path.

#### R2–R6

These are described in the table, with a reproduction or a file reference for each.

## Risk assessment

**Overall risk:** Medium. `publish-verify.sh` and the review and ledger changes are sound. `publish-patch.sh` is close, with one fix that is a single flag.

**Merge recommendation:** Request changes. R1 is an open High on the human-only push. Once it is fixed with a fixture, the rest are Lows that can follow up.

## Testing and operational readiness

The fixtures for the reader and the verify modes are thorough. Missing cases: a module planted in the cwd (R1); `--merged X --into X` (R2); `BODY_FILE` inside `WORKDIR` (R3); `resolve … HEAD` (R4). My experiments are in `/tmp/s5review3/scratch`: `mk.sh`, and e0 to e5 (git 2.43, Python 3.13, bash 5.2, dash). In them: a dry run is clean; a planted `hashlib.py` runs and pushes; `ext::` URLs are blocked by git's defaults, and the clone ignores the cwd repo's config; `.git` paths and symlink traversal in the patch are refused; a full `y` run pushes exactly the verified SHA, and a rerun is refused; a real merge passes `--merged`. I could not run bash 3.2 or the kit's full `tests/run.sh`.

## Positive observations

- Option A is the right call. Pushing `<sha>:refs/heads/<branch>` to `REPO_URL` after verifying that same SHA closes the redirect and moved-ref attacks cleanly.
- The `publish.env` reader is genuinely data-only: known keys only, each once, CR stripped, every value checked for its shape, `--` and explicit refspecs.
- The `WORKDIR` marker plus the `origin` check means there is no destructive path, and there is no `rm -rf` anywhere.
- `harness_publish.py` is small, readable and fails closed on every bad input I tried.
- The history is honest: the reviews are kept, the RED arithmetic adds up, and the evidence admits what is not separately tested.
