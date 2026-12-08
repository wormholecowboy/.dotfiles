# Plan: finish the ernie shutdown on the other machines

ernie was shut down on 2026-12-07. The work computer is done. Do these steps one time on each other machine. Archive this file when the table is full.

| Machine | Hostname | Done |
|---|---|---|
| Work computer | `LVJJUS-…` | 2026-12-07 |
| Mac mini | `bmm.local` | |
| Laptop | `m2-laptop` | 2026-12-07 |
| Cloud machine | `vultr` | |

## Steps

1. Back up the settings, then pull dotfiles:
   - `cp ~/.dotfiles/claude/.claude/settings.json ~/settings.json.bak`. Commit e4d33b4 removed `settings.json` from git, so the pull deletes the local copy.
   - `git -C ~/.dotfiles pull`. The pull removes `skills/ernie/`, `skills/qfb/`, the ernie routing in `CLAUDE.md` and `settings.json`.
   - `mv ~/settings.json.bak ~/.dotfiles/claude/.claude/settings.json`. Git ignores the path now.
   - Already pulled? Restore the file with `git -C ~/.dotfiles show e4d33b4^:claude/.claude/settings.json`, or from the last local commit that holds it (the laptop used 5dc84b9).
2. List the worktrees where ernie is on, before you delete its state:
   - `ls ~/.local/state/ernie/*/`. A `<branch>.jsonl` with no `<branch>.off` next to it is on. `<repo>/.root` holds the repo path.
   - `find ~/things -maxdepth 6 -name .ernie -not -path '*/node_modules/*'`
3. Edit `~/.dotfiles/claude/.claude/settings.json`. Git ignores this file, so each machine has its own copy.
   - `hooks`: delete each entry whose command ends in `ernie" hook || true`. The events are `SessionStart`, `PostToolUse`, `PostToolUseFailure`, `UserPromptSubmit`, `Stop`, `Notification` and `SessionEnd`. Delete an event that becomes empty.
   - `permissions.allow`: delete `Bash(ernie:*)`.
   - `permissions.deny`: delete `Bash(ernie serve:*)`, `Bash(ernie hook:*)`, `Bash(ernie session-sync:*)` and `Edit(**/.ernie/mem/**/items.jsonl)`.
   - `permissions.ask`: delete `Bash(ernie init:*)`.
   - Check: `jq . <file>` passes, and `grep -c ernie <file>` prints `0`.
4. In each repo from step 2:
   - `CLAUDE.local.md`: delete the block from `<!-- ernie:begin` to `<!-- ernie:end -->`. Delete the file if it holds nothing else.
   - Git hooks folder (`.bare/hooks/` or `.git/hooks/`): delete `pre-commit` if its line 2 is `# ernie pre-commit v…`. If `pre-ernie/pre-commit` exists, move it back first.
   - Memory: build `.mem/` in the mem skill layout from `.ernie/mem/<branch>/` before you delete `.ernie/`. Copy `long.md`, `tags.md`, `daily_mem/` and `artifacts/` as they are. Put the open items of `items.jsonl` in `queue.md`. Keep the full item list as `artifacts/ref_ernie_items_<date>.md`. A repo that gets its `.mem/` from a `git pull` needs no migration.
5. Delete `~/.local/bin/ernie`, `~/.local/state/ernie/` and `~/.config/ernie/`.
6. Restart each open Claude session.
