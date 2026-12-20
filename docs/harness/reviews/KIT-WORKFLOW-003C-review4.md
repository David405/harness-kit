# REVIEW — KIT-WORKFLOW-003C

- **Reviewer:** Claude Code subagent (Opus 5.5, claude-opus-5-5)
- **Context:** fresh
- **Executor:** Claude (Opus 5.5), the session that built this slice
- **Base:** ff00f03036773a5c5837ecb96fb4bee4f6f9de4b
- **Reviewed tree:** eeb945eecb12755818039a6e2643c78aa16c65f1
- **Verdict:** changes

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| R1 | High | `scripts/publish-patch.sh` runs the patch's own `publish-verify.sh` before the `y` when the script is run from inside `WORKDIR`. `verify()` calls `sh "$here/publish-verify.sh"`, and `$here` is the script's own folder. If that folder is inside `WORKDIR` (for this kit, the reused clone of harness-kit holds `scripts/publish-patch.sh`), step 3 resets it and step 4 applies the patch over it, so step 6 runs whatever `scripts/publish-verify.sh` the patch supplies. Amendment 4 refuses `PATCH`/`MESSAGE_FILE`/`BODY_FILE` inside `WORKDIR`, but not `$here`. Repro (scratch `e1`): kit at `src/scripts`, a patch that rewrites `scripts/publish-verify.sh` to `touch PWNED_BEFORE_Y`, push `HEAD:refs/heads/sneaky` and print `PASS`. First `NO_PUSH=1 bash src/scripts/publish-patch.sh publish.env` (makes `wd`), then `echo n \| bash wd/scripts/publish-patch.sh publish.env`. Output: "ok: the commit is exactly the tested tree", "Not pushed.", but `PWNED_BEFORE_Y` exists and `git -C remote.git branch` lists `sneaky`. This breaks AC-4 ("runs no code from the patch") and CON-7 | open |
| R2 | High | Step 5's `git commit` (and step 2/3's clone and checkout) run git hooks, so patch code runs before the `y` under a common setup. A global `init.templateDir` or `core.hooksPath` that hands off to the repo's own hooks (as `pre-commit init-templatedir` does with `.pre-commit-config.yaml`) puts a hook in the fresh clone. That hook then runs patch-supplied code with David's credentials at `git commit -q -F`. Repro (scratch `e3`): `GIT_CONFIG_GLOBAL` sets `init.templateDir` to a folder whose `hooks/pre-commit` runs `.githooks/pre-commit` if it exists. The patch adds `.githooks/pre-commit`, which touches a file and pushes `HEAD:refs/heads/sneaky2`. With `NO_PUSH=1` the run ends "stopping before push", yet `PATCH_CODE_RAN` exists and the remote has `sneaky2`. The README's "It runs no code from the patch" is stated without this condition. Fix: `git -c core.hooksPath=/dev/null commit --no-verify` (and the same `-c` on clone, checkout and apply), plus a fixture | open |
| R3 | Medium | The push prompt, the human's only CON-7 control, can be faked through `REPO_URL`. Only a leading `-` is refused, and `printf '%s'` prints control characters as they are. Repro (scratch `e1`, `p2.env`): `REPO_URL=<dir>/ev.git$'\e[2K\r'   Push feat/y to github.com/David405/harness-kit` (a real local path). A terminal shows "Push feat/y to github.com/David405/harness-kit and open a PR into main? [y/N]", and `y` pushes `feat/y` into `ev.git`. `cat -v` of the output shows the `^[[2K^M`. Fix: refuse any value that contains control characters (all keys), and print the target with `%q` or after the check | open |
| R4 | Medium | `harness_findings.py resolve` records a commit that won't exist on master, and AC-5's real-ledger half can't be checked. The evidence says the REV-0001/0002 `fixed` events (commit f002a77) name `bcb644e`, a local commit. But "never pushed from here. David runs `publish-patch.sh` to make the real commit": the fresh clone, apply and commit give a new SHA, so after the merge the ledger's `sha` names nothing on master (R-9). The value is also 7 characters, against amendment 4's full-SHA rule (R4). The ledger isn't in the packet's diff, though the Impact map lists `findings.events.jsonl`. Fix: resolve after the merge, against the merge or change commit (or have `--merged`'s output feed it), and ship the ledger rows where a reviewer can see them | open |
| R5 | Low | Amendment 4's R3 check (`PATCH`/`MESSAGE_FILE`/`BODY_FILE` inside `WORKDIR`) resolves only the parent folder, not the file, so a symlink beside `publish.env` that points into `WORKDIR` passes. Repro (scratch `e1`): `bodylink.md -> wd/body.md`, `BODY_FILE=bodylink.md`. The run passes, and step 3's `git clean -fdq` deletes `wd/body.md`, so `gh pr create --body-file` would fail only after the push. The direct path is refused ("BODY_FILE is inside WORKDIR"). Fix: resolve the file itself (`cd -P` on its dirname, then `readlink` loop, or `python3 -I -c os.path.realpath`) | open |
| R6 | Low | A `REPO_URL` that is a relative path containing `:` (for example `./a:b.git`, which git treats as a local path) is not made absolute (`case *:*`). It is cloned relative to the caller's folder but listed and pushed relative to `WORKDIR` (after `cd`). Repro (scratch `e1`, `p3.env`, run from `caller/`): the clone succeeds from `caller/a:b.git`, then "STOPPED: could not list the branches on ./a:b.git". It fails closed here, but the clone and the push can name different repos. Fix: treat anything without `://` and not scp-shaped (`host:path` with no `/` before the colon) as a path | open |
| R7 | Low | Evidence and bookkeeping counts are inconsistent. The evidence's amendment-3 GREEN line (08:03:14Z) says "316/316 … (270 earlier, unchanged, plus 42 new)", but 270+42 = 312. Amendment 4 later added the 4 cases that make 316, and STATE.md records "GREEN 312/312" for the same run. Amendment 3 says "slice 8 kept lean", but KIT-RELEASE-027 is "ERD-KIT-027 slice 7" in FEATURES.json. "Tested code … differs only in bookkeeping, listed by `git diff --stat 0e3abfd <reviewed commit>`" names a command, not its output, so the reader can't check that the tested scripts are the reviewed ones (review 3 R6 is only half closed) | open |
| R8 | Low | Small code and doc issues. In `scripts/harness_publish.py` the docstring puts the `--merged` description under `--scan` (lines 7-11), and the `--merged` usage lacks `--into`. The attribution regex misses common forms such as `Assisted-by:` and `noreply@anthropic.com` (CON-9). In `publish-patch.sh`, a failing `git reset`/`git commit` (for example gpg signing) exits through `set -e` without the "Nothing was pushed" line. `tests/lib.sh` `pp_repo` still calls `python3 -c` without `-I` (fixture-only) | open |

## Contract compliance (§0)

Profile `service`. Contract `docs/harness/contracts/KIT-WORKFLOW-003C.md`, amendments 1-4, each with a reason and David as approver. There is no tool attribution in the diff's contract, evidence or docs.

**Scope WILL**
1. `publish-verify.sh` branch and merged modes: **Met**. I rebuilt both from the diff and checked them under `dash`: a good branch passes; an orphan fails "no common history"; a moved base fails; merged mode passes the right merge, fails a commit not on `--into`, and prints the author.
2. `publish-patch.sh`, 7 steps: **Partial**. The steps are there and in order, and the push is by `<sha>:refs/heads/<branch>` after `y`. But "the patch is applied, never run" does not hold in two plausible setups (R1, R2).
3. Review-3 follow-ups: REV-0001 and REV-0002 code changes, the R3 wording and the R4 note are **Met** in the diff. `resolve` is **Met** in code, but the real-ledger rows are **Partial** (R4).
4. Docs (README, AGENTS.md, SKILL): **Met**.

**Scope will NOT**: no merge or tag; `gh pr create` runs only after `y`. No scope creep beyond the FEATURES notes that amendment 3 approved.

**Impact map vs diff**: every changed file is in the map. `findings.events.jsonl` is in the map but not in the packet (R4).

**Review fixes checked myself**: review 3: R1 (`-I` on all three Python calls), R2 (m07 INFO line), R4 and R5 are done. R3 is partial (R5 here). R6 is half done (R7 here). Review 2: R2b, R3, R4, R6, R7 and R8 are done, but R1's class (patch code before `y`) is still reachable (R1, R2 here). Review 1: R1, R3, R4, R5, R9, R11, R12 and R13 are confirmed in code and fixtures.

**Success criteria**
- AC-1: **Pass** (fixtures b01-b09; my own reproduction agrees).
- AC-2: **Pass** (b07, m04).
- AC-3: **Pass** (m01-m07; my reproduction of on-base and second parent agrees).
- AC-4: **Fail** as a general claim: "it runs no code from the patch" is false when the script lives in `WORKDIR` (R1) or when git hooks hand off to the repo (R2). The fixtures pass because they always run `@KIT@` from outside `WORKDIR`, with `GIT_CONFIG_GLOBAL=/dev/null`.
- AC-5: **Pass** for the fixtures. The real-ledger half can't be checked from the packet (R4).
- AC-6: **Pass** as amended. `shellcheck -x scripts/publish-patch.sh scripts/publish-verify.sh` is clean in my rebuild, and `bash -n` and `dash -n` are clean. macOS bash 3.2 is CI's job under amendment 4. I found no bash-3.2-only failure by reading (`printf -v`, `$'\r'`, here-strings and `PIPESTATUS` are all in 3.2).

**Gate artifacts**: BASELINE, RED (with reasons, per amendment) and GREEN are recorded. The 316 count is wrong for the amendment-3 run (R7).

## Intent

The change makes "what merges is what was tested" checkable by git object IDs, before the push and after the merge. It also replaces hand-written per-slice publish scripts with one generic, data-driven script that never runs patch code and pushes only on the human's `y`. The key assumption is that nothing in steps 1-6 can run code that the patch supplies. R1 and R2 break it.

## Finding details

#### R1: the kit run from inside WORKDIR runs the patch's publish-verify

**Severity:** High

**Location:** `scripts/publish-patch.sh`, `here=` (line 26) and `verify()` (line 84), used at step 6

**Problem:** `$here` can be inside `WORKDIR`. Steps 3-4 then replace the kit's own `publish-verify.sh`/`harness_publish.py` with the base's and the patch's versions, and step 6 runs them before the prompt.

**Why it matters:** For harness-kit itself, the reused `WORKDIR` is a harness-kit clone, and running its `scripts/publish-patch.sh` is a natural thing to do. The patch's code then runs with David's credentials and can push, and the script still prints that the commit is the tested tree.

**Suggested fix:** Refuse when `phys_dir "$here"` is `$wd` or under it, as is done for `PATCH`, and add a fixture that runs the script from a copy inside the clone.

#### R2: git hooks run during the commit

**Severity:** High

**Location:** `scripts/publish-patch.sh`, steps 2, 3 and 5 (`git clone`, `git checkout -B`, `git commit -q -F`)

**Problem:** Hooks from the user's template folder or global `core.hooksPath` run in the clone. A handoff hook (pre-commit framework, `.githooks` conventions) runs repo content, and at commit time that content is the patch's.

**Why it matters:** Patch code runs and can push before the `y`. This is the same class as review 2 R1 and review 3 R1, through a different door.

**Suggested fix:** `git -c core.hooksPath=/dev/null commit --no-verify -q -F …`, and `-c core.hooksPath=/dev/null` (or `--template=` on clone) for clone and checkout. Add a fixture with a handoff template hook.

#### R3: control characters in REPO_URL fake the prompt

**Severity:** Medium

**Location:** `scripts/publish-patch.sh`, value checks (line 66) and the prompt (line 144)

**Problem:** `REPO_URL`, and `COMPARE_URL` when printed, may hold ESC/CR, which rewrite the terminal line the human reads before answering.

**Why it matters:** The `y` approves a target the human didn't see. `publish.env` is untrusted executor data under the threat model.

**Suggested fix:** Refuse `[[:cntrl:]]` in every value while parsing.

#### R4: the ledger's fixed events name a local-only commit

**Severity:** Medium

**Location:** `scripts/harness_findings.py` `cmd_resolve`; evidence AC-5

**Problem:** `resolve` takes a commit made before publishing. `publish-patch.sh` recreates the commit, so the stored SHA never reaches master. The two real events are also short SHAs and outside the packet.

**Why it matters:** R-9 traceability: the ledger says "fixed in X", and X can't be found.

**Suggested fix:** Resolve after the merge (the `--merged` step gives the commit), store the full SHA, and put the ledger diff in the packet.

#### R5: the inside-WORKDIR check doesn't follow file symlinks

**Severity:** Low

**Location:** `scripts/publish-patch.sh`, lines 76-81

**Problem:** Only `dirname` is resolved. **Why it matters:** The body or message can be deleted or replaced by step 3, and the failure shows only after the push. **Suggested fix:** Resolve the full path.

#### R6: relative REPO_URL with a colon

**Severity:** Low

**Location:** `scripts/publish-patch.sh`, line 73

**Problem / why:** The clone and the push resolve the same relative string against different folders. **Suggested fix:** Better path detection, or require an absolute path or a URL.

#### R7: evidence counts and traceability

**Severity:** Low

**Location:** `docs/harness/evidence/KIT-WORKFLOW-003C.md` (BASELINE/RED/GREEN), `docs/harness/STATE.md`, contract amendment 3

**Problem / why:** A count claimed for a run that couldn't have produced it, and a command named in place of its output. **Suggested fix:** Correct to 312 with a dated note, and paste the `--stat` output.

#### R8: small issues

**Severity:** Low

**Location:** `scripts/harness_publish.py` docstring and `ATTRIBUTION`; `scripts/publish-patch.sh` set -e exits; `tests/lib.sh` `pp_repo`

**Problem / why / fix:** As in the table. Each is cosmetic or a hardening.

## Risk assessment

**Overall risk:** High

**Merge recommendation:** Request changes

`publish-verify.sh` is sound, and I could not make it pass something wrong. `publish-patch.sh` exists to make "nothing from the patch runs and nothing is pushed before `y`" true, and it is still false in two realistic configurations, each shown above with a push to the remote before the human answered. Both fixes are a few lines plus a fixture each.

## Testing and operational readiness

The fixtures are strong for the verifier (tree, blob, orphan, moved base, parents, on-base) and for env parsing. They always run the kit from outside the clone and with `GIT_CONFIG_GLOBAL=/dev/null`, which is exactly why R1 and R2 are invisible to them. Add a fixture for each with a planted hook or script that pushes, asserting that the remote holds only `main`. macOS bash 3.2 is still unrun (CI, amendment 4).

## Positive observations

- The verifier compares tree IDs, insists on a 40-hex tree that exists, and names each differing file with both blob IDs. It is simple and can't be faked.
- `publish.env` parsing is strict: known keys only, `printf -v`, a repeated key refused, a shape check for each value, explicit refspecs, `--` before paths.
- The push is the exact checked SHA by URL, there is a fetch-back re-verify, and the listing fails closed.
- The earlier reviews' findings are fixed test-first, and the evidence is candid about its own earlier misses.
