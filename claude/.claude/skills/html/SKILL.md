---
name: html
description: Add or update one topic in the repo notebook site (`.mem/site/`), a local HTML page that helps the user build their own understanding of a project. Use when the user runs /html, or asks to add something to the repo site, notebook, or project page.
argument-hint: "[extra context] (optional — the topic, or what to add or change; defaults to what we just discussed)"
---

# html

Each repo has one notebook site. The site is for the user to read, not for
Claude. It grows one topic at a time, only when the user asks.

You write markdown only. A script writes all the HTML.

## 1. Find the site folder

Resolve `[mem]` with the Root rule of the `mem` skill. The site folder is
`[mem]/site/`.

- Each topic is one `.md` file in that folder.
- `index.html` and `mermaid.min.js` are build outputs. Never edit them.
- If the folder does not exist, create it with `mkdir -p`. Outside a git repo,
  ask first, as the `mem` skill does.
- On the first build in a repo, tell the user that `index.html` is a build
  output.
- The script prints `Copied mermaid.min.js` when it copies that file (5.5 MB)
  into the site. Tell the user about the file when you see that line.
- The user decides what git tracks. Never change `.gitignore`.

## 2. Select the topic

- List the existing topics first:
  `grep -rHi -E '^(title|tab):' --include='*.md' [mem]/site/`.
- `$ARGUMENTS` is extra context. It can name the topic, or say what to add or
  change.
- With no argument, use the subject that we explained or decided in this
  conversation. If two subjects fit, ask.
- One topic covers one question or one concept.
- If a topic for the subject exists, update that file with `Edit`. Do not
  write the full file again.
- If none exists, create `[mem]/site/<kebab-case-name>.md`. Use only `a-z`,
  `0-9` and single hyphens in the name. The script stops on other names.

## 3. Write the topic

Each file starts with this header:

```markdown
---
title: How the zsh prompt gets the git branch
tab: Shell
commit: a7099a5
files: zsh/.zshrc, zsh/.config/zsh/prompt.zsh
---
```

- `title`: the name in the menu and at the top of the topic.
- `tab`: the group. See section 4.
- `commit`: the output of `git rev-parse --short HEAD`. Set it when you create
  the topic.
- `files`: the source files that the topic describes, as paths from the repo
  root, with commas between them. Leave the line out if the topic describes no
  source file.
- Outside a git repo, or in a repo with no commit, leave out `commit` and
  `files`.

Rules for `commit` on an update:

- Change `commit` only after you read all `files` again and checked each
  statement in the topic.
- If you did not do that check, do not change `commit`. A wrong stamp hides a
  stale topic.
- If a file in `files` has uncommitted changes, tell the user. The topic will
  show as stale after that commit.

Rules for the body:

- Read the source files before you write. Each statement must be true for the
  code as it is now.
- Follow the writing rules in `~/.claude/CLAUDE.md` (ASD-STE100).
- Start with `##` headings. The title comes from the header, so do not write
  a `#` heading.
- Start with one small, real example. Show each step of it. Give the mechanism
  after the example.
- Keep sections short: one idea per paragraph, and a blank line between
  blocks.
- Use a table for a comparison. Use numbered steps for a sequence.
- Use a `mermaid` code fence for a flow or a structure with three or more
  parts.
- Start the fence in column 1, not inside a list. Put each node label in
  double quotes.
- Write file paths and commands in backticks.
- Link to a topic with `#topic-<file-name>`. Link to a heading with
  `#<file-name>--<heading-slug>`. The file name has no `.md`.
- Use raw HTML only when markdown cannot give the layout.

## 4. Tabs

Tabs keep the site in order as it grows. The page shows the tab bar when the
site has two or more tabs.

- Use an existing tab when the topic fits it.
- Add a new tab when the topic fits no existing tab.
- When a tab holds more than about six topics, move a clear group into a new
  tab.
- A tab name has one or two words. Write it the same way in each topic.
- To move a topic, change its `tab:` line.
- A topic with no `tab:` line goes in the `General` tab, which is always first.
  The other tabs are in alphabetical order.

## 5. Build and open

Run the script from inside the repo. It takes no arguments.

```bash
uv run ~/.claude/skills/html/scripts/build_site.py && open [mem]/site/index.html
```

The script prints a line that starts with `Warning:` when it finds a problem.

- For a warning about a topic file, correct the file and run the build again.
- For the Mermaid warning, tell the user to run
  `npm install -g mermaid@12.3.0`. Run the build again after the install.
- `nvm` keeps global packages for each Node version. Tell the user to install
  the package again after a Node upgrade.

## 6. Stale topics

The script prints `Possibly stale: <topic> (<cause>)`. The page shows the same
label and cause.

| Cause | Meaning |
|---|---|
| `N commit(s) changed the source files` | The code changed after `commit` |
| `git does not track the source file(s): ...` | A path in `files` is wrong, or the file moved |
| `git cannot find commit ...` | The `commit` value is wrong, or a rebase removed the commit |
| `git cannot check the source files` | Git failed on the check, for example on a branch with no commit |

If the stale topic is the one that you are updating:

1. For a wrong path, correct the `files` line.
2. Read the source files again.
3. Correct the topic.
4. Set `commit` to the current commit.
5. Run the build again.

For other stale topics, list them for the user. Do not change them unless the
user asks.

## 7. Confirm

Report the topic file, whether you created or updated it, its tab, and the
stale topics.
