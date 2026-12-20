ev_base; mkdir -p src; printf 'GET /screen\nPOST /broadcast\n' > src/api.txt; api_surface 'cat src/api.txt'; ev_commit; printf 'GET /screen\n' > src/api.txt; c=docs/harness/contracts/FX-001.md; awk '{ print } $0 == "|---|---|---|---|" { print "| 2026-12-19 | drop POST /broadcast | replaced by the queue | David |" }' $c > $c.t && mv $c.t $c; git add -A; git commit -qm rm
rv_ok
