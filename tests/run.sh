#!/usr/bin/env bash
# tests/run.sh — run the gate against every fixture and check its expectations.
#
#   bash tests/run.sh               # all fixtures under tests/fixtures
#   bash tests/run.sh <group>       # only tests/fixtures/<group>
#   GATE=/path/to/verify-harness.sh bash tests/run.sh   # test another gate (BASELINE)
#   FIXTURES_DIR=tests/selftest bash tests/run.sh       # runner self-test (must exit 1)
#
# A fixture is a directory with:
#   setup.sh  builds the repo state in an empty temp dir (sources tests/lib.sh)
#   expect    lines: exit=<n> | line=<substring that must appear> | noline=<substring that must not>
#   args      optional: gate arguments, one line
#   env       optional: KEY=VALUE lines exported for the gate run
#   cmd       optional: run this shell command instead of the gate (@KIT@ = kit root)
set -uo pipefail

KIT=$(cd "$(dirname "$0")/.." && pwd)
GATE=${GATE:-$KIT/scripts/verify-harness.sh}
FIXTURES_DIR=${FIXTURES_DIR:-$KIT/tests/fixtures}
case "$FIXTURES_DIR" in /*) ;; *) FIXTURES_DIR=$KIT/$FIXTURES_DIR ;; esac
ROOT=$FIXTURES_DIR${1:+/$1}

[ -d "$ROOT" ] || { echo "no fixtures at $ROOT" >&2; exit 2; }

total=0; bad=0
while IFS= read -r setup; do
  fx=$(dirname "$setup"); name=${fx#"$FIXTURES_DIR"/}
  total=$((total + 1))
  work=$(mktemp -d); mkdir "$work/repo"
  out=$(
    cd "$work/repo" || exit 99
    export KIT
    # shellcheck disable=SC1090
    ( . "$KIT/tests/lib.sh"; . "$setup" ) >/dev/null 2>&1 || { echo "SETUP-ERROR"; exit 98; }
    args=""; [ -f "$fx/args" ] && args=$(cat "$fx/args")
    # shellcheck disable=SC1091
    if [ -f "$fx/env" ]; then set -a; . "$fx/env"; set +a; fi
    if [ -f "$fx/cmd" ]; then
      # a fixture may test another kit script instead of the gate (e.g. test-inventory.sh)
      sh -c "$(sed "s#@KIT@#$KIT#g" "$fx/cmd")" 2>&1
    else
      # shellcheck disable=SC2086
      ${GATE_SH:-sh} "$GATE" $args 2>&1
    fi
    echo "__exit=$?"
  )
  rm -rf "$work"
  got_exit=$(printf '%s\n' "$out" | sed -n 's/^__exit=//p')
  problems=""
  if grep -q '^SETUP-ERROR' <<<"$out"; then problems="setup.sh failed"; fi
  while IFS= read -r e || [ -n "$e" ]; do
    case "$e" in
      exit=*)   [ "$got_exit" = "${e#exit=}" ] || problems="$problems; exit $got_exit, expected ${e#exit=}" ;;
      line=*)   grep -qF -- "${e#line=}" <<<"$out" || problems="$problems; missing line: ${e#line=}" ;;
      noline=*) grep -qF -- "${e#noline=}" <<<"$out" && problems="$problems; unexpected line: ${e#noline=}" ;;
      ''|'#'*) ;;
      *) problems="$problems; bad expect entry: $e" ;;
    esac
  done < "$fx/expect"
  if [ -z "$problems" ]; then printf 'PASS  %s\n' "$name"
  else printf 'FAIL  %s  (%s)\n' "$name" "${problems#; }"; bad=$((bad + 1))
       [ -n "${VERBOSE:-}" ] && printf '%s\n' "$out" | sed 's/^/        /'
  fi
done < <(find "$ROOT" -name setup.sh | sort)

echo
echo "fixtures: $((total - bad))/$total passed"
[ "$total" -gt 0 ] && [ "$bad" -eq 0 ]
