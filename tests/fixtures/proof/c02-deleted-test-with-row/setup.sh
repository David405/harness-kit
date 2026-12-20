ev_base; mkdir -p test/unit; printf "it('one', () => {});\nit('two', () => {});\n" > test/unit/a.spec.ts; ev_commit; git rm -q test/unit/a.spec.ts; changed_rows "| test/unit/a.spec.ts | deleted | encoded insecure behaviour |"; git add -A; git commit -qm del
rv_ok
