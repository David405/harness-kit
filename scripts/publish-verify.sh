#!/bin/sh
# publish-verify.sh — check that what reaches GitHub is exactly what was tested (KIT-WORKFLOW-003C).
#
#   sh scripts/publish-verify.sh --branch <ref> --base <ref> --tree <tested tree>
#       before a PR is opened or reviewed (orphan branch, moved base, any file changed, attribution)
#   sh scripts/publish-verify.sh --merged <commit> --into <base> --tree <tested tree> --head <branch head>
#       after the merge (on base, merged tree, second parent, attribution; prints the author)
#
# Exit 0 ok, 1 a problem, 2 usage. Runs git and python3 only; changes nothing.
here=$(cd "$(dirname "$0")" && pwd)
exec python3 -I -B "$here/harness_publish.py" "$@"
