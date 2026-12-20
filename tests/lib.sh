# tests/lib.sh — helpers for fixture setup scripts. Sourced, never executed.
# Every fixture runs in its own temp dir; nothing here touches the kit checkout.

export GIT_AUTHOR_NAME=fixture GIT_AUTHOR_EMAIL=fixture@example.invalid
export GIT_COMMITTER_NAME=fixture GIT_COMMITTER_EMAIL=fixture@example.invalid
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

# mkrepo: a repo on `main` with an `origin` remote whose HEAD is main, one commit.
mkrepo() {
  git init -q -b main .
  echo "# fixture" > README.md
  git add -A && git commit -q -m init
  git init -q --bare -b main ../origin.git
  git remote add origin ../origin.git
  git push -q origin main
  git remote set-head origin main >/dev/null
}

# ledger <status> [id]: a one-feature FEATURES.json
ledger() {
  cat > FEATURES.json <<JSON
{"project":"fixture","legend":{"status":["FAIL","PENDING_REVIEW","PASS"]},
 "features":[{"id":"${2:-FX-001}","name":"fixture","verify":"bash tests/run.sh","status":"$1"}]}
JSON
}

# contract <dir> <id> <impact-map-rows...>: a minimal contract whose Impact map
# holds the given rows verbatim and whose RED section records an assertion failure.
contract() {
  d=$1; id=$2; shift 2
  mkdir -p "$d"
  {
    echo "# SPRINT CONTRACT — $id"
    echo
    echo "### RED (recorded before EXECUTE)"
    echo "\`npm test\` exit 1: AssertionError: expected 404, got 400"
    echo
    echo "## Impact map"
    echo
    echo "| Path | Change | Status |"
    echo "|---|---|---|"
    for r in "$@"; do echo "$r"; done
    echo
    echo "## Success criteria"
  } > "$d/$id.md"
}

# state <dir> <contract-path>: STATE.md pointing at a contract
state() {
  mkdir -p "$1"
  # shellcheck disable=SC2016  # the backticks are literal Markdown
  printf '# HARNESS STATE\n\n## Current contract\n\n- **Path:** `%s`\n\n## Human-attention inbox\n\n- none\n' "$2" > "$1/STATE.md"
}

# erd27 <id>: a minimal v2.7 ERD at docs/harness/erd/<id>.md with Intake R-1, R-2,
# CON-1, AC-1 (traces R-1, R-2) and slices 1 and 2. Fixtures sed it to break one thing.
erd27() {
  mkdir -p docs/harness/erd
  cat > "docs/harness/erd/$1.md" <<'ERD'
# Fixture — ERD

## Intake

| R-n | Source | Quote | Type | Explicit/Implied |
|---|---|---|---|---|
| R-1 | brief | "screen the destination" | functional | explicit |
| R-2 | brief | "explainable decision" | functional | explicit |

## Constraints and Rules

| CON-n | Rule | Enforced by |
|---|---|---|
| CON-1 | Stay in TypeScript | review |

## Goals and Non-Goals

- **G-1** Block before broadcast.

### Acceptance Criteria / Done Signals

| AC | Done signal | Traces |
|---|---|---|
| AC-1 | blocked address never broadcast, with reason | R-1, R-2 |

## Implementation plan: Feature slices

| Slice | Working behaviour | Functional test | Notes |
| --- | --- | --- | --- |
| 1 | screening | test | |
| 2 | audit | test | |
ERD
}

# contract27 <id> <criteria-line>...: a v2.7 contract (criteria block, Amendments table)
# at docs/harness/contracts/<id>.md with impact map row src/a.ts, pointed at by STATE.
contract27() {
  id=$1; shift
  mkdir -p docs/harness/contracts
  {
    echo "# SPRINT CONTRACT — $id"
    echo
    echo "- [x] \`service\`"
    echo
    echo "### RED (recorded before EXECUTE)"
    echo "2026-12-19T10:00:00Z: \`npm test\` exit 1: AssertionError: expected 403, got 200"
    echo
    echo "## Impact map"
    echo
    echo "| Path | Change | Status |"
    echo "|---|---|---|"
    echo "| \`src/a.ts\` | new | new |"
    echo
    echo "## Success criteria"
    echo
    echo '```criteria'
    for l in "$@"; do echo "$l"; done
    echo '```'
    echo
    echo "## Amendments"
    echo
    echo "| Date | Change | Reason | Approved by |"
    echo "|---|---|---|---|"
  } > "docs/harness/contracts/$id.md"
  state docs/harness "docs/harness/contracts/$id.md"
}

# tp_repo [plan-row]...: v2.7 repo for test-plan fixtures. ERD-FX + contract FX-001 whose
# Impact map covers src/** and test/**, a "## Test plan" table with the given rows, and
# AGENTS.md from $TP_AGENTS (if set). Committed and pushed as main; leaves you on feat/x.
tp_repo() {
  mkrepo; erd27 ERD-FX
  contract27 FX-001 "AC-1 | slice: ERD-FX#1 | traces: R-1, R-2, CON-1 | observable: fixture"
  c=docs/harness/contracts/FX-001.md
  # awk, not sed: a newline in a sed replacement differs between BSD and GNU sed
  # shellcheck disable=SC2016  # literal Markdown backticks
  awk '$0 == "| `src/a.ts` | new | new |" { print "| `src/**` | code | new |"; print "| `test/**` | tests | new |"; next } { print }' "$c" > "$c.tmp" && mv "$c.tmp" "$c"
  { echo; echo "## Test plan"; echo
    echo "| ID | Level | Behaviour | Traces to | Kind | Stand-ins | Why this level |"
    echo "|---|---|---|---|---|---|---|"
    for r in "$@"; do echo "$r"; done; } >> "$c"
  [ -n "${TP_AGENTS:-}" ] && printf '%s\n' "$TP_AGENTS" > AGENTS.md
  git add -A && git commit -q -m base && git push -q origin HEAD:main
  git checkout -q -b feat/x
}

# tp_row <n> <level> <behaviour> [kind]: one plan row
tp_row() { echo "| T$1 | $2 | $3 | AC-1 | ${4:-behaviour} | none | fixture |"; }

# spec <path> <name>...: a Jest-style spec file with one it() per name
spec() { mkdir -p "$(dirname "$1")"; f=$1; shift; { for n in "$@"; do echo "it('$n', () => {});"; done; } > "$f"; }

# --- slice 1c: evidence and ledger fixtures -------------------------------------
# ev_repo <status> [criteria-line...]: a v2.7 contract FX-001 (two criteria by default)
# whose feature has <status>; nothing committed yet (call ev_commit when done).
ev_repo() {
  st=$1; shift
  mkrepo; erd27 ERD-FX
  if [ $# -eq 0 ]; then
    set -- "AC-1 | slice: ERD-FX#1 | traces: R-1, R-2, CON-1 | observable: one" \
           "AC-2 | slice: ERD-FX#1 | traces: R-1, CON-1 | observable: two"
  fi
  contract27 FX-001 "$@"
  ledger "$st"
}
# ev_row <AC> <Result> [Note] [SHA] [UTC]: one Criteria row.
ev_row() {
  echo "| $1 | \`bash tests/run.sh\` | 0 | 3/3 | ${4:-0bba478} | ${5:-2026-12-19T10:00:00Z} | $2 | ${3:-} |"
}
# ev_file <row...>: docs/harness/evidence/FX-001.md with a Criteria table and a Log.
ev_file() {
  mkdir -p docs/harness/evidence
  { echo "# EVIDENCE — FX-001"; echo; echo "## Criteria"; echo
    echo "| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |"
    echo "|---|---|---|---|---|---|---|---|"
    for r in "$@"; do echo "$r"; done
    echo; echo "## Log"; echo; echo "- fixture"; } > docs/harness/evidence/FX-001.md
}
# archive <json-entries>: FEATURES.archive.json holding the given feature objects.
archive() {
  printf '{"project":"fixture","features":[%s]}\n' "$1" > FEATURES.archive.json
}
# budgets <key: value...>: an AGENTS.md with a budgets block.
budgets() {
  { echo "# fixture AGENTS"; echo; echo '```budgets'; for l in "$@"; do echo "$l"; done; echo '```'; } > AGENTS.md
}
# ev_commit [date]: commit everything on main (optionally dated), push, branch feat/x.
ev_commit() {
  git add -A
  if [ -n "${1:-}" ]; then GIT_AUTHOR_DATE=$1 GIT_COMMITTER_DATE=$1 git commit -q -m base
  else git commit -q -m base; fi
  git push -q origin HEAD:main
  git checkout -q -b feat/x
}

# --- KIT-GATES-003: RED and default-branch fixtures ---------------------------
# set_red <line...>: replace the body of FX-001's RED section with the given lines.
set_red() {
  c=docs/harness/contracts/FX-001.md
  printf '%s\n' "$@" > .red.tmp
  awk 'FNR == NR { body = body $0 "\n"; next }
       /^### RED/ { print; print ""; printf "%s", body; print ""; skip = 1; next }
       skip && /^#/ { skip = 0 }
       !skip { print }' .red.tmp "$c" > "$c.tmp" && mv "$c.tmp" "$c" && rm -f .red.tmp
}
# set_profile <name>: FX-001's work-type profile.
set_profile() {
  c=docs/harness/contracts/FX-001.md
  sed "s/^- \[x\] \`service\`/- [x] \`$1\`/" "$c" > "$c.tmp" && mv "$c.tmp" "$c"
}
# g_repo: a v2.7 fixture repo with FX-001, committed on main and pushed; on feat/x.
g_repo() {
  mkrepo; erd27 ERD-FX
  contract27 FX-001 "AC-1 | slice: ERD-FX#1 | traces: R-1, R-2, CON-1 | observable: x"
}
g_commit() {
  git add -A && git commit -q -m base && git push -q origin HEAD:main
  git checkout -q -b feat/x
}

# --- slice 3a: proof, changed tests, API surface, claims ----------------------
# widen_map: FX-001's impact map declares src/**, test/** and README.md.
widen_map() {
  c=docs/harness/contracts/FX-001.md
  # shellcheck disable=SC2016  # literal Markdown backticks
  awk '$0 == "| `src/a.ts` | new | new |" { print "| `src/**` | code | new |"; print "| `test/**` | tests | new |"; print "| `README.md` | docs | new |"; next } { print }' "$c" > "$c.tmp" && mv "$c.tmp" "$c"
}
# proof_block <line...> / api_surface <cmd>: append to FX-001.
proof_block() {
  { echo; echo '```proof'; for l in "$@"; do echo "$l"; done; echo '```'; } >> docs/harness/contracts/FX-001.md
}
api_surface() { { echo; echo "api-surface: $1"; } >> docs/harness/contracts/FX-001.md; }
# changed_rows <row...>: a Changed tests table in FX-001's evidence.
changed_rows() {
  { echo; echo "## Changed tests"; echo; echo "| Test | Change | Why |"; echo "|---|---|---|"
    for r in "$@"; do echo "$r"; done; } >> docs/harness/evidence/FX-001.md
}
# ev_base: a v2.7 PENDING_REVIEW repo (one criterion, passing evidence, wide impact map), uncommitted.
ev_base() {
  ev_repo PENDING_REVIEW "AC-1 | slice: ERD-FX#1 | traces: R-1, R-2, CON-1 | observable: x"
  widen_map
  ev_file "$(ev_row AC-1 Pass)"
}
# svc <fixed|buggy>: the "vulnerable service": screen() should refuse sanctioned addresses.
svc() {
  mkdir -p src
  if [ "$1" = fixed ]; then echo 'DENY = {"0xBAD"}' > src/svc.py; else echo 'DENY = set()' > src/svc.py; fi
  printf '\n\ndef screen(addr):\n    return addr not in DENY\n' >> src/svc.py
}
# proof_test <real|fake|passes>: test/unit/test_screen.py
#   real   — asserts the exploit is refused (fails at base on an assertion)
#   fake   — imports a module that only exists at head (fails at base on import)
#   passes — asserts something already true at base
proof_test() {
  mkdir -p test/unit
  { echo 'import sys'; echo 'sys.path.insert(0, "src")'
    case $1 in
      real)   echo 'from svc import screen'; echo 'assert screen("0xBAD") is False, "a sanctioned address must be refused"' ;;
      fake)   echo 'from deny_list import DENY'; echo 'assert "0xBAD" in DENY' ;;
      passes) echo 'from svc import screen'; echo 'assert screen("0xGOOD") is True' ;;
    esac; } > test/unit/test_screen.py
  [ "$1" = fake ] && echo 'DENY = {"0xBAD"}' > src/deny_list.py
  return 0
}
# vs_repo <fixed|buggy> <real|fake|passes>: base has the bug; feat/x has the proof (and the fix, if fixed).
vs_repo() {
  ev_base; svc buggy; ev_commit ""
  svc "$1"; proof_test "$2"
  proof_block "P-1 | proves: AC-1 | files: test/unit/test_screen.py | cmd: python3 test/unit/test_screen.py"
  git add -A && git commit -q -m fix
}

# --- slice 3b: deliverables, findings register, agent log ----------------------
# manifest <line...>: a deliverables block in FX-001.
manifest() {
  { echo; echo '```deliverables'; for l in "$@"; do echo "$l"; done; echo '```'; } >> docs/harness/contracts/FX-001.md
}
# tm_file [section-to-leave-out]: THREAT_MODEL.md with the seven threat-model sections.
tm_file() {
  : > THREAT_MODEL.md
  for s in "Assets" "Actors" "Trust boundaries" "Entry points" "Threats" "Residual risk" "Out of scope"; do
    [ "$s" = "${1:-}" ] && continue
    printf '## %s\n\n- x\n\n' "$s" >> THREAT_MODEL.md
  done
}
# register [--no-checked] <row...>: docs/harness/findings/FX-001.md
#   row: "F-1 | High | src/svc.py | confirmed | fixed | P-1 | "
register() {
  checked=1; [ "${1:-}" = --no-checked ] && { checked=0; shift; }
  mkdir -p docs/harness/findings
  { echo "# FINDINGS — FX-001"; echo; echo "## Findings"; echo
    echo "| F | Severity | Location | Status | Outcome | Proof | Reason |"; echo "|---|---|---|---|---|---|---|"
    for r in "$@"; do echo "| $r |"; done
    [ "$checked" = 1 ] && { echo; echo "## Checked, nothing found"; echo; echo "- replay protection"; }
    } > docs/harness/findings/FX-001.md
}
# agent_log <row...>: AGENT_LOG.md; row: "1 | Claude (model) | the fix | AC-1 evidence row | "
agent_log() {
  { echo "# AGENT LOG"; echo; echo "## Steps"; echo
    echo "| Step | Agent / model | Produced | Verified by | Corrected or rejected (why) |"; echo "|---|---|---|---|---|"
    for r in "$@"; do echo "| $r |"; done; } > AGENT_LOG.md
}

# --- slice 7a: brownfield onboarding ----------------------------------------------
# bf_repo [red]: a brownfield Node-style repo (no Node needed): colocated specs, CONTRIBUTING
# rules, an ESLint config, a CI workflow, a CLAUDE.md. With "red", its tests fail.
bf_repo() {
  mkrepo
  mkdir -p src scripts .github/workflows
  printf '{\n  "name": "svc",\n  "scripts": {\n    "test": "sh scripts/test.sh",\n    "lint": "sh scripts/lint.sh"\n  }\n}\n' > package.json
  echo '{}' > package-lock.json
  echo 'export const screen = (a: string) => a !== "0xBAD";' > src/screen.ts
  echo "it('refuses a sanctioned address', () => {});" > src/screen.spec.ts
  if [ "${1:-}" = red ]; then printf 'echo "1 failing"\nexit 1\n' > scripts/test.sh
  else printf 'echo "3 passing"\nexit 0\n' > scripts/test.sh; fi
  echo 'exit 0' > scripts/lint.sh
  # shellcheck disable=SC2016  # literal Markdown backticks
  printf '# Contributing\n\n## Rules\n\n- Tests live next to the code they\n  test, as `*.spec.ts` files.\n- Never mock the database; use the docker test database.\n' > CONTRIBUTING.md
  echo '{ "rules": { "no-console": "error" } }' > .eslintrc.json
  printf 'name: ci\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: npm ci\n      - run: npm test\n' > .github/workflows/ci.yml
  printf '# Project notes\n\nAll money values are integers in kobo.\n' > CLAUDE.md
  git add -A && git commit -q -m brownfield && git push -q origin main
}
# asis_erd <con-row...> [-- <divergence-row...>]: docs/harness/erd/ERD-ASIS.md
#   con-row: "CON-1 | rule | CONTRIBUTING.md | quote"   divergence-row: "roots | src | CON-1"
asis_erd() {
  mkdir -p docs/harness/erd
  { echo "# ERD-ASIS — svc: as-is"; echo; echo "## Constraints and Rules"; echo
    echo "| CON | Rule | Source | Quote |"; echo "|---|---|---|---|"
    while [ $# -gt 0 ] && [ "$1" != -- ]; do echo "| $1 |"; shift; done
    [ "${1:-}" = -- ] && shift
    echo; echo "## Divergences from kit defaults"; echo
    echo "| Kit default | Repo | Source |"; echo "|---|---|---|"
    for r in "$@"; do echo "| $r |"; done; } > docs/harness/erd/ERD-ASIS.md
}
# gate_mode <report-only|blocking>: add the Gate mode line to docs/harness/STATE.md
gate_mode() {
  printf '\n## Gate\n\n- **Gate mode:** %s\n' "$1" >> docs/harness/STATE.md
}

# --- slice 7b: ledger triage and fingerprints -------------------------------------
# sl_repo: a "stuck ledger": FX-001 merged with evidence; FX-002 contract only on feat/x;
# FX-003 no contract; FX-004 merged without evidence; FX-005 PASS without proof fields.
sl_repo() {
  mkrepo
  mkdir -p docs/harness/contracts docs/harness/evidence
  for id in FX-001 FX-004; do echo "# SPRINT CONTRACT — $id" > "docs/harness/contracts/$id.md"; done
  echo "# EVIDENCE — FX-001" > docs/harness/evidence/FX-001.md
  f() { printf '{"id":"%s","name":"%s","verify":"bash tests/run.sh","status":"%s"}' "$1" "$1" "$2"; }
  printf '{"project":"fixture","features":[%s,%s,%s,%s,%s]}\n' "$(f FX-001 PENDING_REVIEW)" "$(f FX-002 PENDING_REVIEW)" \
    "$(f FX-003 PENDING_REVIEW)" "$(f FX-004 PENDING_REVIEW)" "$(f FX-005 PASS)" > FEATURES.json
  git add -A && git commit -q -m "FX-001 FX-004 merged" && git push -q origin main
  git checkout -q -b feat/x
  echo "# SPRINT CONTRACT — FX-002" > docs/harness/contracts/FX-002.md
  git add -A && git commit -q -m "FX-002 in progress"
}
# code_file: src/pay.ts with two functions; the second line of refund() is the flagged one.
code_file() {
  mkdir -p src
  printf '%s\n' 'export function charge(n: number) {' '  return n;' '}' '' \
    'export function refund(n: number) {' "${1:-  return n * 2; // TODO cap refunds}" '}' > src/pay.ts
}

# --- slice 4: independent review ----------------------------------------------------
# rv_record <context> <reviewer> <executor> <verdict> [finding-row...]: write FX-001's review
# record for the current tree (the record itself left out) and commit it.
#   finding-row: "REV-0001 | High | what | open"
rv_record() {
  ctx=$1; who=$2; exe=$3; verdict=$4; shift 4
  tree=$(python3 "$KIT/scripts/harness_review.py" tree docs/harness/contracts/FX-001.md --worktree)
  base=$(git rev-parse origin/main)
  mkdir -p docs/harness/reviews
  { echo "# REVIEW — FX-001"; echo
    echo "- **Reviewer:** $who"; echo "- **Context:** $ctx"; echo "- **Executor:** $exe"
    echo "- **Base:** $base"; echo "- **Reviewed tree:** $tree"; echo "- **Verdict:** $verdict"; echo
    echo "## Findings"; echo; echo "| ID | Severity | Finding | Status |"; echo "|---|---|---|---|"
    for r in "$@"; do echo "| $r |"; done; } > docs/harness/reviews/FX-001.md
  git add -A && git commit -q -m review
}
# rv_ok: a passing fresh-context review of the current tree.
rv_ok() { rv_record fresh "Reviewer agent (fresh context)" "Executor agent" ship; }
# rv_change: a committed code change on feat/x after the base (so there is something to review).
rv_change() { mkdir -p src; echo "export const a = 1;" > src/a.ts; git add -A && git commit -q -m change; }

# --- slice 5: publish-verify ----------------------------------------------------------
# pv_repo: main (pushed to origin) plus feat/x, which adds src/a.ts. ../tree holds feat/x's
# tree: the tree that was tested.
pv_repo() {
  mkrepo
  git checkout -q -b feat/x
  mkdir -p src; echo "export const a = 1;" > src/a.ts
  git add -A && git commit -q -m "feat: a"
  git rev-parse 'HEAD^{tree}' > ../tree
}
# pv_merge: merge feat/x into main with a merge commit, as GitHub does; ../head holds the branch head.
pv_merge() {
  git rev-parse feat/x > ../head
  git checkout -q main
  git merge -q --no-ff -m "Merge pull request #1 from feat/x" feat/x
}


# --- slice 8: end to end ------------------------------------------------------------------
# e2e_repo: a fixture "assignment" carried through the whole v2.7 flow, committed on feat/x.
# At base: an ERD with a slice; an approved contract (criteria, RED, an impact map with a grounded
# row, a test plan row for the proof test, an API surface, a proof block, a deliverables manifest); skills, rules and
# budgets; an as-is ERD quoting the repo's own rule, with a divergence; a buggy service; a threat
# model, README sections and a findings register; an earlier
# feature's PASS record with its review; one open finding in the ledger. On feat/x: the fix, a
# proof test that fails at base and passes at head, one new endpoint, a README claim citing F-1, the finding resolved against
# the fix, and (unless E2E_NO_REVIEW=1) a fresh-context review of the exact tree.
# E2E_VERIFY_FAIL=1 makes the feature's verify command fail.
e2e_repo() {
  ev_base
  c=docs/harness/contracts/FX-001.md
  # shellcheck disable=SC2016  # literal Markdown backticks
  awk '$0 == "| `src/**` | code | new |" { print "| `README.md` | the readme | [GROUNDED] |" } $0 != "| `README.md` | docs | new |" { print }' "$c" > "$c.tmp" && mv "$c.tmp" "$c"
  { echo; echo "## Test plan"; echo
    echo "| ID | Level | Behaviour | Traces to | Kind | Stand-ins | Why this level |"
    echo "|---|---|---|---|---|---|---|"
    echo "| T1 | unit | refuses a sanctioned address | AC-1 | proof | none | the screen function alone |"; } >> "$c"
  mkdir -p skills/demo rules tests docs/harness/reviews src
  printf -- '---\nname: demo\ndescription: fixture skill\n---\n\n# demo\n' > skills/demo/SKILL.md
  printf -- '---\ndescription: fixture rule\nalwaysApply: true\nglobs: ""\n---\n\n- be careful\n' > rules/demo.mdc
  if [ "${E2E_VERIFY_FAIL:-}" = 1 ]; then printf '#!/bin/sh\necho "fixtures: 0/1 passed"\nexit 1\n' > tests/run.sh
  else printf '#!/bin/sh\necho "fixtures: 1/1 passed"\n' > tests/run.sh; fi
  budgets "stale-days: 7" "agents-lines: 150"
  echo "# REVIEW — FX-000 (shipped earlier)" > docs/harness/reviews/FX-000.md
  archive '{"id":"FX-000","status":"PASS","passedAt":"2026-12-18","mergeSha":"0000000000000000000000000000000000000000","reviewRef":"docs/harness/reviews/FX-000.md"}'
  svc buggy
  printf 'GET /screen\nPOST /broadcast\n' > src/api.txt; api_surface 'cat src/api.txt'
  proof_block "P-1 | proves: AC-1 | files: test/unit/test_screen.py | cmd: python3 test/unit/test_screen.py"
  printf '## What changed\n\nx\n\n## Production differences\n\nx\n\n## Alerts\n\nx\n' > README.md; tm_file
  printf '# Contributing\n\nEvery screening change ships with a test that fails without it.\n' > CONTRIBUTING.md
  asis_erd "CON-1 | Fixes come with a failing test | CONTRIBUTING.md | Every screening change ships with a test that fails without it." -- \
    "Tests under test/ | Tests under test/unit/ | CONTRIBUTING.md"
  register "F-1 | High | src/svc.py | confirmed | fixed | P-1 | "
  manifest 'D-1 | file: THREAT_MODEL.md | sections: @threat-model' 'D-2 | file: README.md | sections: What changed, Production differences, Alerts' 'D-3 | file: docs/harness/findings/FX-001.md | sections: @findings'
  printf '%s' '[{"category":"security","file":"src/svc.py","symbol":"screen","snippet":"return addr not in DENY","claim":"sanctioned addresses are not refused","severity":"high"}]' > ../f.json
  python3 -B "$KIT/scripts/harness_findings.py" record docs/harness review:FX-000 ../f.json >/dev/null
  ev_commit
  svc fixed; proof_test real
  printf 'GET /screen\nPOST /broadcast\nGET /health\n' > src/api.txt
  echo 'Blocked sanctioned addresses (F-1).' >> README.md
  git add -A && git commit -q -m fix
  python3 -B "$KIT/scripts/harness_findings.py" resolve docs/harness REV-0001 contract:FX-001 HEAD >/dev/null
  git add -A && git commit -q -m "ledger: REV-0001 fixed"
  if [ "${E2E_NO_REVIEW:-}" != 1 ]; then rv_ok; fi
}
