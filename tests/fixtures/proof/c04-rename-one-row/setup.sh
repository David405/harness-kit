ev_base; mkdir -p test/unit; printf "it('one', () => {});\nit('two', () => {});\n" > test/unit/a.spec.ts; ev_commit; printf "it('one', () => {});\nit('deux', () => {});\n" > test/unit/a.spec.ts; changed_rows "| two | renamed to deux | clearer name |"; git add -A; git commit -qm ren
rv_ok
