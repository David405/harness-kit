mkrepo; git checkout -q --orphan feat/x; mkdir -p src; echo "export const a = 1;" > src/a.ts; git add -A; git commit -q -m orphan; git rev-parse "HEAD^{tree}" > ../tree
