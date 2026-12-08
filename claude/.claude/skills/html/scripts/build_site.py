# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown>=3.6,<4"]
# ///
"""Build the repo notebook site: one index.html from the topic .md files.

Run from inside the repo. Outside a git repo, run from the folder that holds
`.mem/` or `long.md`. The script takes no arguments.
"""

import datetime
import html
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify

DEFAULT_TAB = "General"
MERMAID_FILE_NAME = "mermaid.min.js"
MERMAID_INSTALL_COMMAND = "npm install -g mermaid@12.3.0"
MERMAID_CODE_BLOCK = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL)
TABLE_OPEN_TAG = re.compile(r"<table\b[^>]*>")
TOPIC_FILE_STEM = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")

PAGE_STYLE = """
:root {
  --page: #fbfaf7; --panel: #f1efe9; --text: #23262b; --muted: #6a6f78;
  --rule: #dcd8ce; --link: #1f5fa8; --code: #ebe8e0; --accent: #b4532a;
  --ok-bg: #e2f1e4; --ok-text: #24613a; --stale-bg: #fbecc8; --stale-text: #7a5300;
  --bar-height: 3.25rem; --side-padding: 2rem;
}
@media (prefers-color-scheme: dark) {
  :root {
    --page: #16181c; --panel: #1d2026; --text: #e3e5e9; --muted: #969ca8;
    --rule: #30343c; --link: #8ab8f0; --code: #252930; --accent: #e8926a;
    --ok-bg: #1d3a26; --ok-text: #9fd8ae; --stale-bg: #45360f; --stale-text: #f0cf7c;
  }
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
html { scroll-padding-top: calc(var(--bar-height) + 1.5rem); }
body {
  margin: 0; background: var(--page); color: var(--text);
  font: 17px/1.7 Charter, "Iowan Old Style", Georgia, serif;
}
.top-bar, .side-menu, .topic-meta, th { font-family: -apple-system, "Segoe UI", sans-serif; }
.top-bar {
  position: sticky; top: 0; z-index: 1; display: flex; align-items: stretch; gap: 2.5rem;
  min-height: var(--bar-height); padding: 0 1.25rem; overflow-x: auto;
  background: var(--panel); border-bottom: 1px solid var(--rule); font-size: 14px; line-height: 1.5;
}
.site-name { margin: 0; align-self: center; font-size: 1.05rem; font-weight: 700; white-space: nowrap; }
.tabs { display: flex; gap: 1.75rem; }
.tab {
  display: flex; align-items: center; gap: 0.4rem; white-space: nowrap;
  border-bottom: 3px solid transparent; border-top: 3px solid transparent;
  color: var(--muted); text-decoration: none; font-weight: 600;
}
.tab:hover { color: var(--text); }
.tab[aria-current="true"] { color: var(--text); border-bottom-color: var(--accent); }
.tab-count { font-weight: 400; font-size: 12px; color: var(--muted); }
.layout { display: grid; grid-template-columns: 16rem minmax(0, 1fr); }
.side-menu {
  position: sticky; top: var(--bar-height); align-self: start;
  height: calc(100vh - var(--bar-height)); overflow-y: auto;
  padding: 2rem 1.25rem; background: var(--panel); border-right: 1px solid var(--rule);
  font-size: 14px; line-height: 1.5;
}
.side-menu ul { list-style: none; margin: 0; padding: 0; }
.side-menu li { margin: 0.3rem 0; }
.side-menu li ul { margin: 0.3rem 0 1.25rem 0.25rem; padding-left: 0.75rem; border-left: 1px solid var(--rule); }
.side-menu a { color: var(--text); text-decoration: none; }
.side-menu li ul a { color: var(--muted); }
.side-menu a:hover { color: var(--link); }
.stale-mark { margin-left: 0.4rem; color: var(--stale-text); }
.stamp { margin: 2rem 0 0; color: var(--muted); font-size: 12px; }
main { position: relative; padding: 3rem var(--side-padding) 6rem; }
/* Reason: a tab link must end at the page top at each width, so the margin is larger than any side menu. */
[data-tab-panel] { scroll-margin-top: 100000px; }
.parked {
  position: absolute; top: 0; left: var(--side-padding); right: var(--side-padding);
  height: 0; overflow: hidden; visibility: hidden;
}
article { max-width: 46rem; margin: 0 auto 7rem; }
article > header { margin-bottom: 2.5rem; padding-bottom: 1.5rem; border-bottom: 1px solid var(--rule); }
h1 { margin: 0 0 0.75rem; font-size: 2.1rem; line-height: 1.2; }
h2 { margin: 3.5rem 0 1rem; font-size: 1.4rem; line-height: 1.3; }
h3 { margin: 2rem 0 0.75rem; font-size: 1.1rem; }
p, ul, ol, pre, .table-scroll { margin: 0 0 1.25rem; }
article li { margin: 0.4rem 0; }
a { color: var(--link); }
.topic-meta { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.6; }
.badge { display: inline-block; margin-right: 0.5rem; padding: 0.1rem 0.6rem; border-radius: 4px; font-weight: 600; }
.badge.current { background: var(--ok-bg); color: var(--ok-text); }
.badge.stale { background: var(--stale-bg); color: var(--stale-text); }
code { padding: 0.1em 0.35em; border-radius: 3px; background: var(--code); font: 0.85em ui-monospace, Menlo, monospace; }
pre { padding: 1rem 1.25rem; border-radius: 6px; background: var(--code); overflow-x: auto; }
pre code { padding: 0; background: none; }
pre.mermaid { padding: 1rem 0; background: none; text-align: center; }
.table-scroll { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 0.92em; line-height: 1.5; }
th, td { padding: 0.6rem 1rem 0.6rem 0; border-bottom: 1px solid var(--rule); text-align: left; vertical-align: top; }
th { font-size: 12px; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase; color: var(--muted); }
@media (max-width: 800px) {
  :root { --side-padding: 1rem; }
  .layout { display: block; }
  .side-menu { position: static; height: auto; border-right: 0; border-bottom: 1px solid var(--rule); }
  main { padding: 2rem var(--side-padding) 4rem; }
}
"""

PAGE_SCRIPT = """
const tabPanels = [...document.querySelectorAll("[data-tab-panel]")];
let activeTabSlug = null;
let drawQueue = Promise.resolve();
let latestNavigation = 0;

function drawDiagrams(panel) {
  if (!window.mermaid) return drawQueue;
  // Reason: one queue draws one diagram at a time, so two tab changes cannot draw the same diagram.
  drawQueue = drawQueue.then(async () => {
    for (const diagram of panel.querySelectorAll("pre.mermaid:not([data-processed])")) {
      // Reason: a diagram with a syntax error must not stop the navigation.
      await window.mermaid.run({ nodes: [diagram] }).catch(() => {});
    }
  });
  return drawQueue;
}

function showTab(tabSlug) {
  activeTabSlug = tabSlug;
  for (const panel of tabPanels) {
    const isParked = panel.dataset.tabPanel !== tabSlug;
    // Reason: Mermaid measures text. A parked panel keeps its layout, so a diagram that is
    // in progress during a tab change still gets the correct size. display: none would break it.
    panel.classList.toggle("parked", isParked);
    panel.inert = isParked;
  }
  for (const menu of document.querySelectorAll("[data-tab-menu]")) {
    menu.hidden = menu.dataset.tabMenu !== tabSlug;
  }
  for (const button of document.querySelectorAll("[data-tab-button]")) {
    button.setAttribute("aria-current", String(button.dataset.tabButton === tabSlug));
  }
  return drawDiagrams(tabPanels.find((panel) => panel.dataset.tabPanel === tabSlug));
}

function findLinkTarget() {
  if (!location.hash) return null;
  try {
    return document.getElementById(decodeURIComponent(location.hash.slice(1)));
  } catch (malformedHash) {
    return null;
  }
}

async function showLinkTarget() {
  latestNavigation += 1;
  const thisNavigation = latestNavigation;
  const target = findLinkTarget();
  // Reason: a link to an unknown id, or a bare "#" link, must not move the reader to the first tab.
  // A URL with no "#" is the start URL (first load, or Back to it), and that URL shows the first tab.
  const urlHasFragment = location.href.includes("#");
  if (
    urlHasFragment
    && !target
    && activeTabSlug
  ) return;
  const targetPanel = target ? target.closest("[data-tab-panel]") : null;
  // Reason: the drawn diagrams change the page height, so the scroll must wait for them.
  await showTab((targetPanel || tabPanels[0]).dataset.tabPanel);
  // Reason: the reader can start a newer navigation during the wait. Only the newest one scrolls.
  if (thisNavigation !== latestNavigation) return;
  if (!target) return;
  // Reason: the browser also scrolls to the link target. The same call for each target gives one end position.
  target.scrollIntoView();
}

if (window.mermaid) {
  const darkScheme = window.matchMedia("(prefers-color-scheme: dark)").matches;
  window.mermaid.initialize({ startOnLoad: false, theme: darkScheme ? "dark" : "neutral" });
}
window.addEventListener("hashchange", showLinkTarget);
showLinkTarget();
"""


@dataclass
class Topic:
    slug: str
    tab_name: str
    article_html: str
    menu_html: str
    has_diagram: bool
    stale_reason: str


@dataclass
class Tab:
    slug: str
    name: str
    topics: list


@dataclass
class StaleCheck:
    was_run: bool
    reason: str = ""


def warn(message):
    print(f"Warning: {message}")


def command_lines(working_dir, *command):
    try:
        result = subprocess.run(command, cwd=working_dir, capture_output=True, text=True)
    except FileNotFoundError:
        return None
    if result.returncode != 0:
        return None
    return result.stdout.splitlines()


def find_site_dir():
    """Return (site_dir, repo_root). The rule matches the memory root rule of the mem skill."""
    current_dir = Path.cwd()
    toplevel = command_lines(current_dir, "git", "rev-parse", "--show-toplevel")
    if toplevel:
        repo_root = Path(toplevel[0])
        return repo_root / ".mem" / "site", repo_root
    if (current_dir / "long.md").is_file():
        return current_dir / "site", None
    return current_dir / ".mem" / "site", None


def read_topic_file(topic_path):
    text = topic_path.read_text()
    if not text.endswith("\n"):
        text += "\n"
    if not text.startswith("---\n"):
        return {}, text
    header, separator, body = text[4:].partition("\n---\n")
    if not separator:
        return {}, text
    front_matter = {}
    for line in header.splitlines():
        key, _, value = line.partition(":")
        front_matter[key.strip().lower()] = value.strip()
    return front_matter, body


def check_stale(repo_root, written_at_commit, source_files):
    if (
        repo_root is None
        or not written_at_commit
        or not source_files
    ):
        return StaleCheck(was_run=False)
    if command_lines(repo_root, "git", "cat-file", "-e", f"{written_at_commit}^{{commit}}") is None:
        return StaleCheck(was_run=True, reason=f"git cannot find commit {written_at_commit}")
    # Reason: git log accepts an unknown path and reports no commits, so a wrong path would look current.
    untracked_files = [
        name
        for name in source_files
        if command_lines(repo_root, "git", "ls-files", "--error-unmatch", "--", name) is None
    ]
    if untracked_files:
        return StaleCheck(was_run=True, reason=f"git does not track the source file(s): {', '.join(untracked_files)}")
    commits_since = command_lines(
        repo_root, "git", "log", "--oneline", f"{written_at_commit}..HEAD", "--", *source_files
    )
    if commits_since is None:
        return StaleCheck(was_run=True, reason="git cannot check the source files")
    if commits_since:
        return StaleCheck(was_run=True, reason=f"{len(commits_since)} commit(s) changed the source files")
    return StaleCheck(was_run=True)


def stale_badge_html(stale_check):
    if not stale_check.was_run:
        return ""
    if not stale_check.reason:
        return '<span class="badge current">Current</span>'
    return f'<span class="badge stale">Possibly stale</span>{html.escape(stale_check.reason)}.<br>'


def build_topic(topic_path, repo_root):
    topic_slug = topic_path.stem
    # Reason: the stem goes into element ids and links, and the id scheme needs a stem with no double hyphen.
    if not TOPIC_FILE_STEM.fullmatch(topic_slug):
        sys.exit(f"Topic file names must be kebab-case (a-z, 0-9 and single hyphens): {topic_path.name}")
    front_matter, body = read_topic_file(topic_path)
    if not front_matter:
        warn(f"{topic_path.name} has no header")
    title = front_matter.get("title") or topic_slug
    written_at_commit = front_matter.get("commit", "")
    source_files = [name.strip() for name in front_matter.get("files", "").split(",") if name.strip()]

    converter = markdown.Markdown(
        extensions=["fenced_code", "tables", "toc", "sane_lists"],
        extension_configs={
            # Reason: all topics share one page. The double hyphen keeps each heading id unique,
            # and apart from the topic ids ("topic-...") and the tab ids ("tab-...").
            "toc": {"slugify": lambda value, separator: f"{topic_slug}--{slugify(value, separator)}"}
        },
    )
    body_html = converter.convert(body)
    # Reason: Mermaid reads the text of <pre class="mermaid">, not of a <code> block.
    body_html, diagram_count = MERMAID_CODE_BLOCK.subn(r'<pre class="mermaid">\1</pre>', body_html)
    body_html = TABLE_OPEN_TAG.sub(lambda tag: f'<div class="table-scroll">{tag.group(0)}', body_html)
    body_html = body_html.replace("</table>", "</table></div>")
    if any(heading["level"] == 1 for heading in converter.toc_tokens):
        warn(f"{topic_path.name} has a # heading; start the body with ## headings")

    stale_check = check_stale(repo_root, written_at_commit, source_files)
    is_stale = bool(stale_check.reason)
    commit_html = f"Written at commit <code>{html.escape(written_at_commit)}</code>" if written_at_commit else ""
    article_html = (
        f'<article id="topic-{topic_slug}"><header><h1>{html.escape(title)}</h1>'
        f'<p class="topic-meta">{stale_badge_html(stale_check)}{commit_html}</p></header>{body_html}</article>'
    )
    # Reason: the markdown library already escapes the heading names.
    heading_links = "".join(
        f'<li><a href="#{html.escape(heading["id"])}">{heading["name"]}</a></li>' for heading in converter.toc_tokens
    )
    stale_mark = '<span class="stale-mark" title="Possibly stale">&#9679;</span>' if is_stale else ""
    menu_html = f'<li><a href="#topic-{topic_slug}">{html.escape(title)}</a>{stale_mark}<ul>{heading_links}</ul></li>'
    return Topic(
        slug=topic_slug,
        tab_name=front_matter.get("tab") or DEFAULT_TAB,
        article_html=article_html,
        menu_html=menu_html,
        has_diagram=diagram_count > 0,
        stale_reason=stale_check.reason,
    )


def group_topics_by_tab(topics):
    default_tab_slug = slugify(DEFAULT_TAB, "-")
    tabs_by_slug = {}
    for topic in topics:
        # Reason: the slug is the tab id in the page, so names with the same slug must share one tab.
        # A slug with a hyphen at its start would make a tab id that looks like a heading id.
        tab_slug = slugify(topic.tab_name, "-").strip("-") or "untitled"
        first_tab_name = DEFAULT_TAB if tab_slug == default_tab_slug else topic.tab_name
        tab = tabs_by_slug.setdefault(tab_slug, Tab(slug=tab_slug, name=first_tab_name, topics=[]))
        tab.topics.append(topic)
        if topic.tab_name != tab.name:
            warn(f'{topic.slug}.md has tab "{topic.tab_name}", which joins the tab "{tab.name}"')
    # Reason: the default tab holds topics with no group yet, so it stays first; the others sort by name.
    return sorted(tabs_by_slug.values(), key=lambda tab: (tab.slug != default_tab_slug, tab.slug))


def find_installed_mermaid(site_dir):
    global_modules = command_lines(site_dir, "npm", "root", "-g")
    if not global_modules:
        return None
    installed_library = Path(global_modules[0]) / "mermaid" / "dist" / MERMAID_FILE_NAME
    if not installed_library.is_file():
        return None
    return installed_library


def copy_mermaid_library(site_dir):
    """Return True when the site folder holds the Mermaid library after this call."""
    site_copy = site_dir / MERMAID_FILE_NAME
    installed_library = find_installed_mermaid(site_dir)
    if installed_library is None:
        return site_copy.is_file()
    if not site_copy.is_file() or site_copy.stat().st_size != installed_library.stat().st_size:
        shutil.copyfile(installed_library, site_copy)
        print(f"Copied {MERMAID_FILE_NAME} into {site_dir}")
    return True


def build_page(site_name, tabs, head_commit, with_mermaid):
    tab_buttons = ""
    side_menus = ""
    panels = ""
    for tab in tabs:
        tab_buttons += (
            f'<a class="tab" href="#tab-{tab.slug}" data-tab-button="{tab.slug}">{html.escape(tab.name)}'
            f'<span class="tab-count">{len(tab.topics)}</span></a>'
        )
        side_menus += f'<ul data-tab-menu="{tab.slug}">{"".join(topic.menu_html for topic in tab.topics)}</ul>'
        panels += (
            f'<section id="tab-{tab.slug}" data-tab-panel="{tab.slug}">'
            f'{"".join(topic.article_html for topic in tab.topics)}</section>'
        )

    tab_bar = f'<div class="tabs">{tab_buttons}</div>' if len(tabs) > 1 else ""
    commit_stamp = f"<br>at commit {html.escape(head_commit)}" if head_commit else ""
    mermaid_tag = f'<script src="{MERMAID_FILE_NAME}"></script>' if with_mermaid else ""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{html.escape(site_name)}</title><style>{PAGE_STYLE}</style></head><body>"
        f'<header class="top-bar"><p class="site-name">{html.escape(site_name)}</p>{tab_bar}</header>'
        f'<div class="layout"><nav class="side-menu">{side_menus}'
        f'<p class="stamp">Built {datetime.date.today().isoformat()}{commit_stamp}</p></nav>'
        f"<main>{panels}</main></div>"
        f"{mermaid_tag}<script>{PAGE_SCRIPT}</script></body></html>"
    )


def main():
    site_dir, repo_root = find_site_dir()
    topic_paths = sorted(site_dir.glob("*.md")) if site_dir.is_dir() else []
    if not topic_paths:
        sys.exit(f"No topic .md files in {site_dir}")

    topics = [build_topic(topic_path, repo_root) for topic_path in topic_paths]
    site_has_diagram = any(topic.has_diagram for topic in topics)
    with_mermaid = site_has_diagram and copy_mermaid_library(site_dir)

    head_commit = ""
    if repo_root is not None:
        head_commit = (command_lines(repo_root, "git", "rev-parse", "--short", "HEAD") or [""])[0]
    site_name = f"{(repo_root or Path.cwd()).name.lstrip('.')} notebook"
    tabs = group_topics_by_tab(topics)

    index_path = site_dir / "index.html"
    index_path.write_text(build_page(site_name, tabs, head_commit, with_mermaid))

    print(f"Built {index_path}: {len(topics)} topic(s) in {len(tabs)} tab(s)")
    for topic in topics:
        if topic.stale_reason:
            print(f"Possibly stale: {topic.slug} ({topic.stale_reason})")
    if site_has_diagram and not with_mermaid:
        warn(f"Mermaid is not installed, so diagrams show as text. Run: {MERMAID_INSTALL_COMMAND}")


if __name__ == "__main__":
    main()
