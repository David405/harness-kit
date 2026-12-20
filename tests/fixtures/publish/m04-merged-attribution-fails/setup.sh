pv_repo; git commit -q --amend -m "feat: a" -m "Generated with Claude Code"; git rev-parse "HEAD^{tree}" > ../tree; pv_merge
