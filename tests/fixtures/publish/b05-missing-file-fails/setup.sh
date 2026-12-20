pv_repo; echo b > src/b.ts; git add -A; git commit -qm b; git rev-parse "HEAD^{tree}" > ../tree; git rm -q src/b.ts; git commit -qm rm
