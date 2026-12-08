## learnings
- [claude-hooks] UserPromptSubmit + SessionStart: plain stdout (exit 0) → added to Claude context. SessionStart matchers: startup|resume|clear|compact|fork (docs, 2026-10-02)
- [claude-hooks] Stop hook block = top-level `{"decision":"block","reason":"…"}`; `stop_hook_active` not listed in hooks reference
- [claude-hooks] PostToolUse Bash `tool_response` shape undocumented — capture real payload before parsing
- [claude-hooks] `claude -p --resume <id>` on a session open elsewhere interleaves into one transcript; open TUI never sees it → can't push into a live session. Channels can (research preview: `notifications/claude/channel`, `--dangerously-load-development-channels server:<name>`; Team/Enterprise orgs need `channelsEnabled`)
- [claude] Claude Code Bash tool replays zsh config via shell snapshot; $CLAUDECODE=1 set — guard aliases/options on it (f20e1ff)
- [aws] Claude uses AWS_PROFILE=saml + AWS_REGION=us-west-2 (settings env); saml2aws writes [saml] profile; profile has no region in ~/.aws/config (659f489)
- [settings] `syncClaudeAiSkills: false` in user settings stops the claude.ai skill sync; the next launch moves synced skills to ~/.claude/skills/.trash/. A folder deleted by hand comes back on the next sync (docs, 77a2fe3).
- [claude] Skill frontmatter honors `effort:` (Claude Code 2.1.311 loader); a misspelled key is ignored silently.
- [review] Native /code-review runs as a forked background agent and returns a JSON findings block. It accepts a PR number, branch or path. It does not accept a commit SHA or range (probe 2026-11-18).
- [review] Native /code-review default scope = `@{upstream}...HEAD` (or `main...HEAD`) plus uncommitted changes.
- [review] /code-review `high` runs 8 finder angles inline with no subagents. Only `max` starts reviewer subagents; `max` inside a wrapper agent is untested.
- [review] The CLAUDE.md §10 loop on the html skill ran 1 initial review and 4 fix reviews: 39 findings, 0 critical or high, about 630k subagent tokens (2026-12-08).
- [claude] The user prefers a normal skill with an argument to a new star command (html skill, 2026-12-08).
- [claude] The Bash safety check blocks `rm -rf` on a path that has a shell variable. Use a literal path or `"${VAR:?}"`.
- [html] Headless Chrome: `--screenshot` of a scrolled page shows a false offset, and `--virtual-time-budget` gives all Mermaid diagrams one id. Use `--remote-debugging-port` for timing tests.
## gotchas
- [claude] A user skill with the same name as a native skill (e.g. `code-review`) hides the native one. Name custom skills differently.
- [nvim] always update `lua/wormholecowboy/core/keymaps.lua` when adding/editing keybindings anywhere in the config
- [claude-hooks] hook exit code 2 = blocking error, and Go panics exit 2 → Go hook handlers must recover and exit 0
- [claude-hooks] dotfiles hooks calling tools built in ~/things/myc must guard on the binary (`[ -x … ] && … || true`); ~/things/myc isn't synced by dotfiles, missing binary = hook error every tool call
- [herdr] herdr ctrl+hjkl plugin link points at lazy clone `~/.local/share/nvim/lazy/vim-herdr-navigation`; nvim no longer uses it → `:Lazy clean`/`:Lazy sync` deletes it and breaks herdr nav. Fine once herdr removed.
- [mem] In a OneDrive folder, do not delete a folder and then make a new one with the same name before the deletion syncs. OneDrive renames the new folder to `<name> 2` (seen 2026-12-07 with `.mem`). Move or rename in place, and check the name after the sync.
- [html] Mermaid measures text in its container. A diagram drawn in a `display: none` element gets a 16x16 SVG and keeps `data-processed`. Keep an inactive tab in layout (`visibility: hidden` and `inert`).
- [claude] `nvm` keeps global npm packages per Node version. A Node upgrade removes them (mermaid for the html skill; the superblocks MCP path).
## arch
- [ernie] shut down 2026-12-07: dotfiles holds no ernie pieces now (hooks, permission rules, ernie skill and CLAUDE.md §4/§7 routing are removed). Source + spec + memory stay in ~/things/myc/ernie.
- [claude] ~/.claude/{CLAUDE.md,agents,skills,commands,settings.json} are symlinks into ~/.dotfiles/claude/.claude/, so an edit there affects every project.
- [mem] The mem skill runs *um and *op in the main thread; there is no memory subagent (c974ee3).
- [html] `/html` writes one topic `.md` per subject to `[mem]/site/`. `build_site.py` (`uv run`, no arguments) builds `index.html` with tabs and a stale label per topic. Details → decisions.md (2026-12-08).
## reference
- [claude] Claude Code improvement plan → .mem/artifacts/plan_claude-code-improvements.md
- [review] /cr skill: N rounds of native /code-review in fresh agents → ~/.dotfiles/claude/.claude/skills/cr/SKILL.md (182e2bf)
- [claude] Prompt audit open items (flags, plugin findings) → .mem/artifacts/ref_prompt-audit.md
- [ernie] spec + build plan → ~/things/myc/ernie/.mem/artifacts/ (spec_ernie.md, plan_ernie_build.md)
