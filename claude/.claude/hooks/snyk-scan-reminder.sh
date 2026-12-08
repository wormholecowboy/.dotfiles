#!/bin/sh
# PostToolUse hook for Edit and Write.
# Tells Claude, one time per session, to scan new code with the Snyk MCP tool.
# Does nothing on a machine that has no Snyk MCP server.

command -v jq >/dev/null 2>&1 || exit 0

hook_input="$(cat)"
edited_file_path="$(printf '%s' "$hook_input" | jq -r '.tool_input.file_path // empty' 2>/dev/null)"
session_id="$(printf '%s' "$hook_input" | jq -r '.session_id // empty' 2>/dev/null)"

[ -n "$edited_file_path" ] || exit 0
[ -n "$session_id" ] || exit 0

# Reason: the session id becomes part of a path, so only plain id characters are safe.
case "$session_id" in
  *[!A-Za-z0-9_-]*) exit 0 ;;
esac

# Languages that Snyk Code can scan.
case "$edited_file_path" in
  *.js|*.jsx|*.mjs|*.cjs|*.ts|*.tsx|*.vue) ;;
  *.py|*.go|*.java|*.kt|*.scala|*.swift) ;;
  *.rb|*.erb|*.php|*.cs|*.vb) ;;
  *.c|*.cc|*.cpp|*.cxx|*.h|*.hpp) ;;
  *.cls|*.trigger) ;;
  *) exit 0 ;;
esac

# Reason: mkdir is atomic, so it is both the "already reminded" check and the marker.
reminder_marker_dir="${TMPDIR:-/tmp}/claude-snyk-scan-reminder-$session_id"
mkdir "$reminder_marker_dir" 2>/dev/null || exit 0

# Reason: the Snyk MCP server is set per machine in ~/.claude.json, not in the dotfiles.
jq -e '(.mcpServers // {}) | keys | any(test("snyk"; "i"))' "$HOME/.claude.json" >/dev/null 2>&1 || exit 0

jq -n '{
  hookSpecificOutput: {
    hookEventName: "PostToolUse",
    additionalContext: "Snyk rule for this session: run the snyk_code_scan tool on new or changed first-party code in a Snyk-supported language. If the scan finds security issues in that code or its dependencies, fix them with the context from the Snyk results. Scan again after the fixes. Repeat until the scan finds no new issues."
  }
}'
