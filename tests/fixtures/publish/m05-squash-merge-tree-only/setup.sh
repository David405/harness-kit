pv_repo; git checkout -q main; git merge -q --squash feat/x; git commit -qm squash; git rev-parse feat/x > ../head
