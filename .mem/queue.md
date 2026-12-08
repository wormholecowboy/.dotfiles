---
updated: 2026-12-07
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
## qs
- [claude] architect-reviewer agent: remove `Write, Edit` from its tools, keep it as it is, or delete it? (asked 2026-11-18)
