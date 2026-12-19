ev_base; mkdir -p test/unit; printf "it('one', () => {});\nit('two', () => {});\n" > test/unit/a.spec.ts; ev_commit; git mv test/unit/a.spec.ts test/unit/b.spec.ts; git commit -qm mv
