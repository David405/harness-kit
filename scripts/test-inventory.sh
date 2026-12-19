#!/bin/sh
# test-inventory.sh — which tests a change added, removed or renamed.
#
#   scripts/test-inventory.sh <before.json> <after.json>
#
# Inputs are the runner's own machine output, captured before and after the change:
#   jest / vitest --json · go test -json · pytest --json-report
# Anything else prints "SKIP  test-inventory: ..." with the reason (exit 0).
exec python3 "$(dirname "$0")/harness_tests.py" inventory "$@"
