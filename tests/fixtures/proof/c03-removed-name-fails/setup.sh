ev_base; mkdir -p test/unit; printf "it('one', () => {});\nit('two', () => {});\n" > test/unit/a.spec.ts; ev_commit; printf "it('one', () => {});\n" > test/unit/a.spec.ts; git commit -qam rm
