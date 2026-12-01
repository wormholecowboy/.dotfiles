-- Rex config, migrated from tmux, Herdr and Ghostty.

local function focused_process(ctx)
  local ok, process = pcall(rex.call, "block.method", {
    session_id = ctx.session_id,
    block_id = ctx.block_id,
    method = "process",
  })
  if not ok or type(process) ~= "table" then
    return {}
  end
  return process.foreground or {}
end

-- Like tmux `switch-client -l`. The server's focus history holds the pane you last
-- focused in another session, and the call moves focus back to that pane. That move
-- is a focus change too, so repeated presses go back and forth between two sessions.
-- The history is per principal, so every app window and client shares it.
rex.action{
  name = "session_last",
  title = "Go to Last Session",
  run = function(ctx)
    -- Reason: the call moves focus on the server, so run it only when an app will
    -- show the result. A `rex do` call has origin "api".
    if not ctx.session_id or ctx.origin == "api" then
      return
    end
    local ok, history_step = pcall(rex.call, "focus_history.reverse", {
      not_session_id = ctx.session_id,
    })
    if not ok or type(history_step) ~= "table" then
      rex.log("warn", "session_last: focus_history.reverse failed: " .. tostring(history_step))
      return
    end
    if not history_step.reversed then
      rex.log("info", "session_last: no other session in the focus history")
      return
    end
    rex.client.queue("session.select", {
      session_id = history_step.session_id,
      window_id = history_step.window_id,
    })
  end,
}

-- The popup closes by itself when lazygit exits.
rex.action{
  name = "lazygit_popup",
  title = "Lazygit Popup",
  run = function(ctx, args)
    rex.call("session.new_layer", {
      session_id = ctx.session_id,
      bounds = { 0.05, 0.05, 0.9, 0.9 },
      layout = {
        block = {
          flavor = "com.superlogical.terminal.shell",
          label = "lazygit",
          options = { command = { "lazygit" }, cwd = focused_process(ctx).cwd or "" },
        },
      },
      focus = true,
    })
  end,
}

-- Reason: as with vim-tmux-navigator, these programs get ctrl+hjkl themselves.
-- nvim hands focus back to Rex at a split edge (see the nvim tmux-navigator spec).
local key_owning_programs = { nvim = true, vim = true, view = true, fzf = true }
local direction_keys = { left = "ctrl+h", down = "ctrl+j", up = "ctrl+k", right = "ctrl+l" }

rex.action{
  name = "navigate",
  title = "Navigate Pane or Vim Split",
  args = { direction = "string" },
  run = function(ctx, args)
    if key_owning_programs[focused_process(ctx).name] then
      rex.client.queue("pane.send_key", { key = direction_keys[args.direction] })
      return
    end
    rex.client.queue("pane.focus", { direction = args.direction })
  end,
}

rex.bind("ctrl+h", "navigate", { direction = "left" })
rex.bind("ctrl+j", "navigate", { direction = "down" })
rex.bind("ctrl+k", "navigate", { direction = "up" })
rex.bind("ctrl+l", "navigate", { direction = "right" })

-- Prefix: ctrl+a starts every sequence; ctrl+a twice sends ctrl+a to the pane.
rex.bind("ctrl+a>ctrl+a", "pane.send_key", { key = "ctrl+a" })

-- Sessions
rex.bind("ctrl+a>s", "session.switch")
rex.bind("ctrl+a>shift+d", "session.switch")
rex.bind("ctrl+a>shift+l", "session_last")
rex.bind("ctrl+a>shift+4", "session.rename")

-- Tabs
rex.bind("ctrl+a>c", "client.tab.new")
rex.bind("ctrl+a>p", "client.tab.previous")
rex.bind("ctrl+a>n", "client.tab.next")
rex.bind("ctrl+a>,", "client.tab.rename")

-- Panes
rex.bind("ctrl+a>shift+'", "pane.split", { direction = "down" })
rex.bind("ctrl+a>shift+5", "pane.split", { direction = "right" })
rex.bind("ctrl+a>shift+p", "pane.split", { direction = "right" })
rex.bind("ctrl+a>g", "lazygit_popup")
rex.bind("ctrl+a>[", "pane.copy_mode.enter")
rex.bind("ctrl+a>h", "pane.focus", { direction = "left" })
rex.bind("ctrl+a>j", "pane.focus", { direction = "down" })
rex.bind("ctrl+a>k", "pane.focus", { direction = "up" })
rex.bind("ctrl+a>l", "pane.focus", { direction = "right" })
rex.bind("ctrl+a>x", "pane.close")
rex.bind("ctrl+a>`", "pane.resize", { amount = 5, direction = "right" })
rex.bind("ctrl+a>shift+`", "pane.resize", { amount = 5, direction = "left" })
rex.bind("ctrl+a>-", "pane.resize", { amount = 5, direction = "up" })
rex.bind("ctrl+a>shift+=", "pane.resize", { amount = 5, direction = "down" })

-- Config
rex.bind("ctrl+a>r", "client.config.reload")

-- Repeat mode: tmux `bind -r` keys, repeatable without the prefix.
rex.mode("repeat", { exclusive = true })
rex.bind("ctrl+a>ctrl+r", "client.mode.enter", { name = "repeat" })
rex.bind("repeat/enter", "client.mode.exit")
rex.bind("repeat/escape", "client.mode.exit")
rex.bind("repeat/`", "pane.resize", { amount = 5, direction = "right" })
rex.bind("repeat/shift+`", "pane.resize", { amount = 5, direction = "left" })
rex.bind("repeat/-", "pane.resize", { amount = 5, direction = "up" })
rex.bind("repeat/shift+=", "pane.resize", { amount = 5, direction = "down" })

-- Ghostty: shift+enter sends ESC CR (alt+enter).
rex.bind("shift+enter", "pane.send_key", { key = "alt+enter" })
