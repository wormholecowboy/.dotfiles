# Enviroment-based aliases
if [[ $(uname) == "Linux" ]]; then
  alias cat="batcat"
  bat_command="batcat"
  alias aider="aider --read ~/.dotfiles/misc/ai-coding-rules-work.md"
else 
  alias cat="bat"
  bat_command="bat"
  alias aider="aider --model vertex_ai-language-models/gemini-2.5-flash-preview-05-20 --read ~/.dotfiles/misc/ai-coding-rules-home.md"
fi

alias nvs='nvim $(find . -type f | fzf -m --preview="$bat_command --color=always {}")' # tab for multi select
alias cds='cd $(find . -type d | fzf)'
alias sp='nvim ~/things/misc/scratchpad.md'

alias aidg='aider --model vertex_ai-language-models/gemini-2.5-flash-preview-05-20 --read ~/.dotfiles/misc/ai-coding-rules-home.md'

alias ga="git add -A"
alias gb="git branch -a"
alias gc="git commit"
alias gcb="~/.dotfiles/zsh/scripts/git-bare.sh"
alias gco="git checkout"
alias gd="git diff"
alias gf="git fetch"
alias gl="git log"
alias glg="git log --graph --all --date=short --pretty=format:'%C(yellow)%h %C(green)%ad %C(blue)%an%C(auto)%d %C(reset)%s'"
alias glo="git log --date=short --pretty=format:'%C(yellow)%h %C(green)%ad %C(blue)%an%C(auto)%d %C(reset)%s'"
gls() {
  git log --oneline --grep="$1"
}
alias gp="git push"
alias gs="git status -s"
alias gst="git status"
alias gwa="git worktree add"
alias gwr="git worktree remove"
alias gwm="~/.dotfiles/zsh/scripts/gwm"
# alias gwf="git fetch origin '*:*' --update-head-ok"

alias nrd="npm run dev"
alias nv='nvim'
alias py='python3'
alias lf='lfcd'
alias cl="clear"
alias rst="exec zsh"

alias ls="lsd -lha --group-dirs=first"
alias ll="lsd -lha --color=always --group-dirs=first | less -r"
alias lt="lsd -l  --tree"
alias lsn="lsd -lh  --group-dirs=first"
alias rmdir="rm -rf"

alias evim="nvim $HOME/.config/nvim"
alias ezsh="nvim $HOME/.zshrc"
alias etm="nvim $HOME/.tmux.conf"
alias pn="nvim $HOME/things/pnotes/"
alias et="nvim $HOME/temp"
alias eb="nvim $HOME/temp/blank.txt"

alias -g ...='../..'
alias -g ....='../../..'
alias -g .....='../../../..'
alias -g ......='../../../../..'

alias specs="inxi -Fxxxc0z"
alias grep="grep --color=auto"

alias awsl="source ~/.dotfiles/zsh/scripts/export-aws-creds.sh"
alias awh="source ~/things/scripts/aws-wormhole/aws-main.sh"
alias eclog="~/.dotfiles/zsh/scripts/login-ec2.sh"
alias rds="~/.dotfiles/zsh/scripts/rds-tunnel.sh"
alias tfa="terraform apply"
alias tfi="terraform init"
alias tfv="terraform -v"
alias tfp="terraform plan"

alias cc="source ~/.dotfiles/zsh/scripts/cc"
alias claudep="CLAUDE_CONFIG_DIR=~/.claude-personal claude"
alias clauder="CLAUDE_CONFIG_DIR=~/.claude-rebar claude"
alias claudelv="CLAUDE_CONFIG_DIR=~/.claude-lead-venture claude"

# Reason: the mem skill keeps memory directly in a non-git folder, keyed on ./long.md.
# Inside a git repo it uses <repo>/.mem instead, so a bare long.md there would be ignored.
mkmem() {
  local mem_dir="${1:-.}"
  mkdir -p "$mem_dir" && cd "$mem_dir" || return 1
  if git rev-parse --show-toplevel &>/dev/null; then
    echo "mkmem: $PWD is inside a git repo; run /mem there instead" >&2
    return 1
  fi
  touch long.md
}

# Ash sandbox - isolated Claude session with network restrictions
alias ash-sandbox="~/things/myc/ash/main/tools/ccli/claude-sandbox.sh"

# Reason: Claude Code's Bash tool replays this shell config. Pretty-printing aliases
# and zsh's `=cmd` / no-match-glob errors break the commands it pipes and chains.
if [[ -n $CLAUDECODE ]]; then
  unalias ls cat 2>/dev/null
  setopt no_equals no_nomatch
fi
