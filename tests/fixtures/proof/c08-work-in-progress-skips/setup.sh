ev_repo FAIL; widen_map; mkdir -p test/unit; printf "it('one', () => {});\nit('two', () => {});\n" > test/unit/a.spec.ts; ev_commit; git rm -q test/unit/a.spec.ts; git commit -qm del
