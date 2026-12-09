# Decisions

## 2026-12-09: claude — text to send opens as an editable browser page

**Problem:** text for another person sat in the terminal between `"""` lines. A copy from the terminal loses the paragraphs and bullets, and the text cannot be edited before the copy.

**Changes made:**
- `claude/.claude/CLAUDE.md` §8 Output Style, "Text to send": Claude writes each message to an HTML page in the session scratchpad and opens it with `open`. Each message is a `contenteditable` div with a Copy button that copies rich text and plain text.
- Removed the `"""` rule and the note about markdown blockquotes.

**Trade-off:** the page needs a browser on the same machine, so `open` does nothing useful on a headless machine such as `vultr`. The scratchpad is per session, so old drafts do not stay. Edits on the page are lost on a reload.

## 2026-12-08: zsh — three scripts moved in from `~/things/scripts`

**Problem:** `.zshrc` and two aliases loaded files from `~/things/scripts`, which is a different repo. A machine with the dotfiles and without that repo got an error at each shell start.

**Changes made:**
- `zsh/.config/zsh/dirchanger.sh` (new copy): the aliases `1`–`9` and the function `d`. `.zshrc` sources it from `~/.config/zsh/`, because the shell loads it at each start, the same as `aliases.sh`.
- `zsh/scripts/git-bare.sh` and `zsh/scripts/export-aws-creds.sh` (new copies): commands that the aliases `gcb` and `awsl` run.
- `claude/.claude/CLAUDE.md` §9 and two `.mem/` notes now name `~/.dotfiles/zsh/scripts/` as the scripts folder.

- `zsh/.config/zsh/aliases.sh`: removed the alias `awh`. Its script, `~/things/scripts/aws-wormhole/aws-main.sh`, did not work and is deleted.

**Trade-off:** on each other machine, pull the dotfiles before the scripts repo. If the deletion of the originals arrives first, each new shell prints an error for `dirchanger.sh`. The cht.sh, Reaper and source-highlight files were not moved; nothing in the dotfiles uses them. The Reaper files stay in `~/things/scripts`, because a personal machine still uses them.

## 2026-12-08: Snyk rule moved to a hook; code review passes share one subagent

**Problem:** the Snyk rule sat at the end of the global `CLAUDE.md`, so it loaded on every machine. Only the work computer has the Snyk MCP server. The code review process started a fresh subagent for each initial pass, and each subagent had to read the change from zero.

**Changes made:**
- `claude/.claude/hooks/snyk-scan-reminder.sh` (new): a `PostToolUse` hook for `Edit` and `Write`. It adds the Snyk scan rule to the context one time per session, after the first edit of a file in a Snyk Code language. It does nothing when `~/.claude.json` has no Snyk MCP server or when `jq` is missing.
- `claude/.claude/settings.json`: new `PostToolUse` entry. The command uses the `~/.dotfiles` path, so no machine needs a new symlink in `~/.claude/hooks/`.
- `claude/.claude/CLAUDE.md`: removed the Snyk block.
- `claude/.claude/CLAUDE.md` Code Review section: one subagent runs all the initial passes and the security pass, one after another. The fix review still starts a new subagent.
- `claude/.claude/CLAUDE.md`: deleted the Subagents section (§10), because the Agent tool instructions already cover most of it. Code Review is now §10. The `*sub` and `*cr` lines in §4 match.

**Trade-off:** the hook only reminds; it does not block a turn that has no scan. A context compaction can remove the reminder, and the hook does not send it again in that session. One reviewer for all initial passes has less independence between passes than fresh reviewers.

## 2026-12-07: ernie — removed from the Claude config

**Problem:** ernie did not work for me, so I shut it down. Its hooks ran in every Claude session, and its rules routed memory to `.ernie/mem/`.

**Changes made:**
- `claude/.claude/settings.json`: removed the ernie hook entry from `SessionStart`, and the 6 events that held only the ernie hook (`PostToolUse`, `PostToolUseFailure`, `UserPromptSubmit`, `Stop`, `Notification`, `SessionEnd`). Removed the ernie permission rules (1 allow, 4 deny, 1 ask).
- `claude/.claude/skills/ernie/`: deleted (`SKILL.md`, `rules.json`).
- `claude/.claude/CLAUDE.md` §4 and §7: `*um`, `*mr` and `*op` go to the mem skill only. Memory lives in `.mem/` again.
- `claude/.claude/skills/qfb/`: deleted (`SKILL.md`, `old_questions.py`), with its `/qfb` reminder in `claude/.claude/CLAUDE.md` §8. The ratings stay in `claude/.claude/question-feedback/`.
- The binary `~/.local/bin/ernie`, `~/.local/state/ernie/` and `~/.config/ernie/` are deleted on the work computer. `./install.sh` in `~/things/myc/ernie/main` builds the binary again.
- On the work computer, each `.ernie/mem/<branch>/` folder was moved to a `.mem/` folder in the mem skill layout, and each `.ernie/` folder was deleted.

**Trade-off:** on a machine where the steps are not done yet, a repo where ernie was on keeps its memory in `.ernie/mem/<branch>/`, and the mem skill does not read that folder. The steps are in `.mem/artifacts/plan_ernie_shutdown_other_machines.md`.

## 2026-11-30: Claude settings — deny reads of the MySQL login file

**Problem:** `~/.mylogin.cnf` holds the MySQL passwords. The file is only obfuscated, so `my_print_defaults -s` or a short script can decode it. Only a CLAUDE.md rule stopped Claude from reading it, and `Bash(cat:*)` was allowed.

**Changes made:**
- `claude/.claude/settings.json` `permissions.deny`: `Read(~/.mylogin.cnf)`, `Bash(*mylogin*)`, `Bash(my_print_defaults*)`. Deny rules win over allow rules. The `mysql` client still reads the file itself, because its command line does not name the file.

**Trade-off:** a Bash pattern matches only the command text. A command that builds the path in a different way (a variable, `$HOME/.my*`) can still get past it. The CLAUDE.md rule stays as the second guard.

## 2026-11-30: global CLAUDE.md — required multi-pass code review

**Problem:** Generated code got one review or none. The native `/code-review` skill runs its reviewers in parallel, so no reviewer sees the findings of another.

**Changes made:**
- `claude/.claude/CLAUDE.md` §11 (new): 2–5 sequential review passes, each in a fresh subagent that gets all earlier findings. A separate `security-review` pass runs for code that touches security. Findings get a severity. Fixes happen in the main thread after all passes; low-risk fixes are automatic, judgment calls go to the user. Fixes get at least one more pass. A `critical`/`high` finding in pass 3–5 stops the process.
- §4: new `*cr` shorthand. §10: the code-review pointer now goes to §11.

**Trade-off:** more passes cost more tokens and time on small changes.

## 2026-11-23: pre-commit hook scans for secrets and PII

**Problem:** Nothing stopped a commit that added an API key, a private key, a `.env` file, or personal data. No scanner (gitleaks, trufflehog) is installed.

**Changes made:**
- `githooks/scan-secrets.sh`: a scanner that uses only bash, awk and grep. It checks only the lines that the staged diff adds, so old content does not block a new commit. It looks for key and token formats, hardcoded secret assignments, credentials in URLs, SSNs, card numbers and email addresses. It also blocks sensitive file names (`.env`, `id_rsa`, `*.pem`, ...). `--all` scans every tracked file and only reports.
- `githooks/pre-commit`: runs the scanner.
- This repo: `git config core.hooksPath githooks` (local config, not tracked). Run it again after a fresh clone.

**Trade-off:** Regex rules give false positives. Add `secret-scan:allow` to a line to allow it, or run `git commit --no-verify`.

## 2026-11-16: tmux lazygit opens in a zoomed split, not a popup

**Problem:** A tmux popup takes all keyboard input. While lazygit was open in the popup, `prefix+L` (`switch-client -l`) went to lazygit, so tmux did not go to the last session. `man tmux` (3.8) has no option to let prefix bindings work inside a popup. herdr had the same problem (see `herdr/.config/herdr/compromises.md`).

**Changes made:**
- `tmux/.tmux.conf`: `prefix+g` and `prefix+G` now use `split-window -Z -c "#{pane_current_path}"` in place of `display-popup`. lazygit opens full screen in a zoomed pane, and the pane closes when lazygit exits.

**Trade-off:** lazygit no longer floats over the panes. If you go to another session, lazygit stays open in the zoomed pane.

## 2026-11-13: mem skill — `./.mem/` in non-git working folders

**Problem:** Bare mode put memory files loose in any non-git folder. In a working folder like `~/Desktop`, `long.md`, `artifacts/` and the rest mixed with the user's own files.

**Changes made:**
1. `claude/.claude/skills/mem/SKILL.md` Root: bare mode (flat files) now applies only when `./long.md` exists, i.e. folders made by `mkmem`. Any other non-git folder uses `./.mem/`, and `/mem` asks before it creates one.
2. `claude/.claude/agents/mem-ops.md` and `claude/.claude/CLAUDE.md` §7: same rule.
3. `~/Desktop`: moved the memory files into `~/Desktop/.mem/`; `~/Desktop/CLAUDE.md` names the location.
## 2026-11-12: Claude gives every reply-able item a unique handle

**Problem:** Claude used the priority label (`P1`, `P2`) as the only label on questions. Two questions with the same priority had no handle I could use to reply to one of them.

**Changes made:**
- `claude/.claude/CLAUDE.md` §8 Output Style: new "Handles" bullet. Each question, issue, finding or option gets a unique handle (`Q1`, `Q2` ...), skipped only when there is one item. The "Questions" bullet now shows the format `**Q1 (P1):** ...`.

## 2026-11-04: Claude may ask several questions at once

**Problem:** The "one question at a time" rule made a planning session slow. ernie's page now lists the questions in order, so several open questions are easy to answer.

**Changes made:**
- `claude/.claude/CLAUDE.md` §8 Output Style: removed the one-question-at-a-time rule. The priority label on each question stays. `*one` still asks for one question at a time.

## 2026-11-04: Claude writes prose in ASD-STE100

**Problem:** Claude's replies used long sentences, passive voice and loose verbs. The ernie repo already had STE rules in its `CLAUDE.local.md` block, but other repos had none.

**Changes made:**
- `claude/.claude/CLAUDE.md` §8: new "Writing (ASD-STE100)" subsection with the seven STE rules from ernie's block. STE covers all prose Claude writes (replies, questions, docs, memory). Code, commands, quoted text, commit messages and code comments keep their own rules. The existing §8 bullets moved under "General".
- The file loads only in Claude Code, so claude.ai chat is not affected. In ernie repos the rules repeat ernie's block; the repeat does no harm.

## 2026-10-21: mem skill bare mode — memory in non-git folders

**Problem:** The `mem` skill and `mem-ops` agent found the memory folder with `git rev-parse --show-toplevel`, which fails in a plain folder. Quick throwaway memory folders (e.g. `OneDrive/temp/mems/<topic>`) had no defined home, so each session improvised.

**Changes made:**
1. `claude/.claude/skills/mem/SKILL.md`: new Root section resolves `[mem]` — git repo → `<toplevel>/.mem`; no repo → the current folder itself ("bare mode", same layout without the `.mem/` wrapper). Bare mode with no `./long.md` asks before setting up, so `/mem` in a random folder can't scatter files. All trigger steps now use `[mem]/...`.
2. `claude/.claude/agents/mem-ops.md`: same root rule (prefers a path passed in its prompt), and brought in line with the skill's current layout — `queue.md` holds next/qs (dailies no longer carry them forward), `artifacts/<prefix>_<topic>.md`, `tags.md` upkeep, `blocked` instead of `status`.
3. `zsh/.config/zsh/aliases.sh`: `mkmem [dir]` creates/enters the folder and touches `long.md` so `/mem` treats it as a memory folder; refuses inside a git repo.
4. `claude/.claude/CLAUDE.md` §7: one-line mention of bare mode.

## 2026-08-01: vim-herdr-navigation moved to lazy.nvim (nvim side) — dropping the `~/things/myc` clone

**Problem:** The nvim keymaps were loaded by `dofile`-ing `~/things/myc/vim-herdr-navigation/editor/nvim.lua`. That clone isn't carried by dotfiles sync, so on machines without it `<C-h/j/k/l>` didn't map at all and tmux pass-through into nvim broke (bare tmux panes fine, dead inside nvim).

**Changes made:**
- nvim now installs `paulbkim-dev/vim-herdr-navigation` via lazy.nvim (folded into the `vim-tmux-navigator` spec, `lazy = false`, loads `editor/nvim.lua` from lazy's install dir). Deleted `after/plugin/herdr-nav.lua`. Detail in nvim `agent/decisions.md` (2026-08-01 entry).
- The herdr side (`navigate.sh` via `herdr plugin link` + config.toml keybinds) is unchanged and still works.

### ✅ Completed on the herdr machine (2026-08-03)

The herdr link was re-pointed at lazy's clone: `herdr plugin unlink` + `herdr plugin
link ~/.local/share/nvim/lazy/vim-herdr-navigation` + `herdr server reload-config`
(applied, no diagnostics). Both clones were at the same commit with no local changes
before the switch, and the old `~/things/myc/vim-herdr-navigation` clone is deleted.

The lazy install dir is now the single source for both nvim and herdr. Caveat:
removing the plugin from the nvim config would also break the herdr link (shared
clone), and a `Lazy clean` while the spec is removed would delete it.

## 2026-07-31: herdr trial — tmux-parity config, tmux left untouched

**Problem:** Evaluating herdr (terminal workspace manager) as a possible tmux replacement. Needed the muscle-memory bindings ported without breaking the existing tmux setup during the trial.

**Changes made:**
1. Built `herdr/.config/herdr/config.toml` mirroring `.tmux.conf`: prefix `ctrl+a`, `prefix+s` workspace picker, `prefix+o` native fuzzy goto, `prefix+r` reload, `prefix+[` copy mode, `prefix+"`/`prefix+%` splits, lazygit popups on `prefix+g`/`G`, nvim scratch pane on `prefix+P`, fzf multi-select workspace kill on `prefix+K` (via `herdr workspace list` JSON + jq), dracula theme.
2. Adopted [vim-herdr-navigation](https://github.com/paulbkim-dev/vim-herdr-navigation) (cloned to `~/things/myc/vim-herdr-navigation`, registered with `herdr plugin link`) for bare `ctrl+h/j/k/l` vim-aware pane navigation — replaces an equivalent homegrown script.
3. nvim: `<C-h/j/k/l>` now mapped by the plugin's `editor/nvim.lua` (loaded from `after/plugin/herdr-nav.lua`), which detects herdr vs tmux via env vars at runtime — see nvim's `agent/decisions.md` for detail.
4. Last-workspace jump (tmux `prefix+L` / `switch-client -l`): herdr 0.7.5 has no MRU action and its API exposes only current focus. A polling-watcher script worked but was removed as too much machinery — left unresolved until herdr ships a native action (see compromises.md).
5. Full mapping rationale, gaps, and unverified items logged in `herdr/.config/herdr/compromises.md`.

**Result:** herdr usable with tmux muscle memory; `.tmux.conf` unchanged and tmux fully functional — the two coexist, nvim picks the right multiplexer per session.

**Maintenance notes:**
- Config edits apply live via `herdr config check && herdr server reload-config` (or `prefix+r` inside herdr).
- The nav plugin is a linked local clone — since 2026-08-03 it lives under lazy.nvim (`~/.local/share/nvim/lazy/vim-herdr-navigation`); update via `:Lazy update` in nvim.

## 2026-02-02: Optimize zsh startup time

**Problem:** Shell boot time was ~2.4s

**Changes made:**
1. Removed duplicate NVM block (was loading twice)
2. Removed duplicate `compinit` call (Docker had added a second one)
3. ~~Implemented lazy loading for NVM~~ (reverted 2026-04-09 — was causing issues)
4. Cached zoxide and starship init scripts (source static files instead of `eval`)

**Result:** 2.37s → 0.58s (75% faster)

**Maintenance notes:**
- After upgrading zoxide: `zoxide init zsh > ~/.config/zsh/zoxide.zsh`

## 2026-02-02: Replace starship with custom zsh prompt

**Problem:** Starship was an extra dependency to maintain

**Changes made:**
1. Created `~/.config/zsh/prompt.zsh` with native zsh prompt using `vcs_info`
2. Removed starship cached init script and config directory
3. Prompt replicates starship look: orange path (#FFA825), green git branch with white brackets

**Result:** Same 0.58s startup, one less dependency

**File:** `zsh/.config/zsh/prompt.zsh`

## 2026-04-09: Remove NVM lazy loading

**Problem:** Claude Code shells don't source `.zshrc`, so the lazy-load stubs never existed in those shells — meaning `node`/`npm` were unavailable to Claude Code's Bash tool.

**Changes made:**
1. Replaced lazy-load stubs with direct NVM sourcing in `.zshrc`

**Result:** NVM loads eagerly on shell startup (trades some startup time for reliability). Claude Code shells can access node/npm via PATH set by NVM.

## 2026-06-10: NVM `--no-use` + `.zshenv` PATH

**Problem:** Eager NVM sourcing accounted for ~80% of shell startup (~1050ms of ~1300ms). Most of the cost was `nvm_auto`/`nvm_ensure_version_installed` — the auto-`nvm use` step, not loading the function itself.

**Changes made:**
1. Created `zsh/.zshenv` that resolves the NVM default alias chain (`default` → `lts/*` → `lts/krypton` → `v24.14.1`) and prepends that version's bin to `PATH`, without sourcing `nvm.sh`. `.zshenv` is read by *all* zsh invocations including non-interactive (Claude Code's Bash tool, scripts) — fixes the 2026-04-09 regression at the root.
2. Changed `.zshrc` NVM source to use `--no-use` flag (per [nvm-sh/nvm#1261](https://github.com/nvm-sh/nvm/issues/1261)) — loads the `nvm` command but skips the slow auto-activation.
3. Dropped the duplicate `nvm.sh` source (both paths were the same symlinked file).
4. Symlinked `~/.zshenv → .dotfiles/zsh/.zshenv` (matching the `.zshrc` pattern).

**Result:** 1.29s → 0.24s startup (~5x faster). `node`/`npm` available in interactive shells, non-interactive shells, and Claude Code's Bash tool. `nvm` command still works interactively.

**Maintenance notes:**
- If `nvm alias default` is ever changed, `.zshenv` re-resolves on next shell startup — no manual action needed.

## 2026-06-10: Daily compinit audit (skip compaudit on most startups)

**Problem:** After the NVM fix, `compaudit` was the next biggest cost (~65ms, ~30% of remaining startup). It runs a security audit of every directory in `$fpath` on every shell start — overkill when the dirs haven't changed.

**Changes made:**
1. Replaced unconditional `compinit` with a daily-audit pattern: run full `compinit` (with audit) only if `~/.zcompdump` is older than 24 hours; otherwise use `compinit -C` (skips audit, trusts cached dump).
2. Wrapped the conditional in an anonymous function with `emulate -L zsh -o extendedglob` because the `(#q...)` glob qualifier needs `EXTENDED_GLOB`, which isn't globally enabled. Initial attempt without this silently fell through and `-C` never fired.

**Result:** 0.24s → 0.18s (compinit 75ms → 7ms). Total project: 1.29s → 0.18s, ~7x faster than baseline.

**Caveat:** If you add a new completion script to `$fpath`, it may not be picked up until either (a) 24h passes, or (b) you `rm ~/.zcompdump` to force a rebuild.

## 2026-12-08: `html` skill — one notebook site per repo

**Problem:** An explanation of a project stays in the chat, and the chat does not last. `.mem/` holds short notes for Claude, which are hard for a person to read.

**Changes made:**
1. Added the `html` skill (`claude/.claude/skills/html/`). `/html [extra context]` adds or updates one topic in `[mem]/site/` and builds the page.
2. Claude writes one markdown file per topic. `scripts/build_site.py` (run with `uv run`) writes `index.html`: tabs, menu, spacing, date and commit stamp.
3. Each topic header records a commit and its source files. The script uses `git log <commit>..HEAD -- <files>` to label a topic "possibly stale".
4. Diagrams use Mermaid from a global npm install (`npm install -g mermaid@12.3.0`). The script copies `mermaid.min.js` next to the page, so the page makes no network request.
5. Removed the `*mr` command from the `mem` skill and from `CLAUDE.md`. The command was not in use, and its search would also read the site topics.

**Options not selected:**
- A mirror of all `.mem/` files. The site is for understanding, not a full record.
- Raw HTML written by Claude. Each update costs more tokens, and the look changes between updates.
- A published Artifact page. Work repo content stays on the machine.
- A CDN for Mermaid.

**Maintenance notes:**
- `nvm` keeps global packages per Node version. After a Node upgrade, install Mermaid again. Sites that are already built keep their own copy.
- `index.html` and `mermaid.min.js` (5.5 MB) are build outputs. Each repo decides if git tracks them.
