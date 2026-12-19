g_repo; git add -A; git commit -qm b; git push -q origin HEAD:main; git push -q origin HEAD:trunk; git remote set-head origin trunk >/dev/null; echo wip > wip.txt
