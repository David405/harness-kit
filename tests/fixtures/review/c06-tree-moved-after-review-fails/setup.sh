ev_base; echo "UNCHANGED-FILE-MARKER" > untouched.md; ev_commit; rv_change; rv_ok; echo "export const a = 2;" > src/a.ts; git commit -qam tweak
