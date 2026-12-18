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
