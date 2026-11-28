-- Reason: at an nvim split edge, focus crosses into the next tmux or Rex pane.
-- Rex sends ctrl+hjkl to nvim when nvim is in front, so nvim decides the move.
local function navigate(wincmd_key, direction, tmux_command)
  if vim.env.TMUX and vim.env.TMUX ~= "" then
    vim.cmd(tmux_command)
    return
  end
  local previous_window = vim.api.nvim_get_current_win()
  vim.cmd("wincmd " .. wincmd_key)
  if vim.api.nvim_get_current_win() ~= previous_window then
    return
  end
  -- Reason: `rex` targets the session that holds $REX_BLOCK; `-s` takes only a session ID.
  if vim.env.REX_BLOCK and vim.env.REX_BLOCK ~= "" then
    vim.fn.system({ "rex", "focus", direction })
  end
end

return {
  "christoomey/vim-tmux-navigator",
  -- Reason: without this, the plugin's own maps replace the ones below when it loads.
  init = function()
    vim.g.tmux_navigator_no_mappings = 1
  end,
  cmd = {
    "TmuxNavigateLeft",
    "TmuxNavigateDown",
    "TmuxNavigateUp",
    "TmuxNavigateRight",
    "TmuxNavigatePrevious",
  },
  keys = {
    { "<c-h>", function() navigate("h", "left", "TmuxNavigateLeft") end, desc = "Navigate left (vim/tmux/Rex)" },
    { "<c-j>", function() navigate("j", "down", "TmuxNavigateDown") end, desc = "Navigate down (vim/tmux/Rex)" },
    { "<c-k>", function() navigate("k", "up", "TmuxNavigateUp") end, desc = "Navigate up (vim/tmux/Rex)" },
    { "<c-l>", function() navigate("l", "right", "TmuxNavigateRight") end, desc = "Navigate right (vim/tmux/Rex)" },
    { "<c-\\>", "<cmd><C-U>TmuxNavigatePrevious<cr>" },
  },
}
