tp_repo "$(tp_row 1 unit "refuses a key without the scope")"; spec src/key.spec.ts "refuses a key without the scope"; git add -A && git commit -q -m t
