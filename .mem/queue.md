---
updated: 2026-12-08
---
## next
- [ernie] Finish the ernie shutdown on the Mac mini, the laptop and the cloud machine → .mem/artifacts/plan_ernie_shutdown_other_machines.md
- [settings] On the work machine, move the work info from claude/.claude/settings.json to ~/.claude/settings.local.json (the repo is PUBLIC): the `autoMode` block, the LeadVenture marketplace URL and the VPS IP `45.76.0.220`. Then rewrite the git history (`git filter-repo`) and force-push by hand.
- [claude] Claude Code fixes backlog (#2,#4–#10 + runners-up) → .mem/artifacts/plan_claude-code-improvements.md
- [mem] .mem writes lossy: add a Stop-hook auto-commit and make dailies append-only (plan #2; git-track and main-thread writes are done)
- [review] Run /cr once from start to end on a small change. Test `max` inside the wrapper agent before using it.
- [athena] Athena deny rules inert; build permanent ~/.dotfiles/zsh/scripts/athq w/ read-only guard (plan #4)
- [aws] ask admin to raise HLV_Developer_Admin MaxSessionDuration (now 3600)
- [herdr] delete herdr binary `~/.local/bin/herdr` later (user reverted to tmux 2026-11-15; herdr kept for now)
  also remove: herdr/ dir, zsh/scripts/herdr-workspace-status.sh, claude/.claude/hooks/herdr-agent-state.sh + SessionStart entry in claude/.claude/settings.json, herdr in claude/.claude/skills/dot/SKILL.md, ~/.config/herdr/
- [html] On the Mac mini, the laptop and the cloud machine: run `npm install -g mermaid@12.3.0` and confirm that `uv` is installed.
- [html] Run /html one time in a real repo (only scratch trials so far). Decide there if git tracks `index.html` and `mermaid.min.js`.
- [settings] The superblocks MCP server does not start on the work machine: its command points to node v24.14.1, and the current node is v24.22.1.
## qs
- [claude] architect-reviewer agent: remove `Write, Edit` from its tools, keep it as it is, or delete it? (asked 2026-11-18)
- [review] Does the CLAUDE.md §10 fix-review loop need a round limit? It ran 4 fix reviews on the html skill. (asked 2026-12-08)
