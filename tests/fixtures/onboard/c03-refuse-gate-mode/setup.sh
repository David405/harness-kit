export TP_AGENTS="$(printf '%s\n' '# AGENTS' '' '```tests' 'gate-mode: off' '```')"; tp_repo "$(tp_row 1 unit one)"; spec test/unit/a.spec.ts one; git add -A; git commit -qm t
