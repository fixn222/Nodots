-- Gives Neovim's tokyonight.nvim the colours of your Nodots theme; every plugin it knows follows along.
-- Load it after require("tokyonight").setup(opts). The Theme Builder runs it again in every open Neovim.
local map = { -- a Tokyo Night colour (red, green, blue), and what it is in this theme
  { 26, 27, 38, "1a1b26" },
  { 36, 40, 59, "24283b" },
  { 65, 72, 104, "414868" },
  { 120, 124, 153, "787c99" },
  { 192, 202, 245, "c0caf5" },
  { 122, 162, 247, "7aa2f7" }, -- blue
  { 247, 118, 142, "f7768e" },
  { 255, 158, 100, "ff9e64" },
  { 224, 175, 104, "e0af68" },
  { 158, 206, 106, "9ece6a" },
  { 115, 218, 202, "73daca" },
  { 125, 207, 255, "7dcfff" },
  { 187, 154, 247, "bb9af7" },
  { 22, 22, 30, "16161e" },
  { 15, 16, 26, "0f101a" },
  { 31, 35, 53, "1f2335" },
  { 41, 46, 66, "292e42" },
  { 59, 66, 97, "3b4261" },
  { 50, 52, 74, "32344a" },
  { 68, 75, 106, "444b6a" },
  { 40, 52, 87, "283457" },
  { 42, 27, 40, "2a1b28" },
  { 169, 177, 214, "a9b1d6" },
  { 172, 176, 208, "acb0d0" },
  { 143, 152, 196, "8f98c4" },
  { 115, 122, 162, "737aa2" },
  { 86, 95, 137, "565f89" },
  { 84, 92, 126, "545c7e" },
  { 255, 122, 147, "ff7a93" },
  { 185, 242, 124, "b9f27c" },
  { 125, 166, 255, "7da6ff" },
  { 13, 185, 215, "0db9d7" },
  { 173, 142, 230, "ad8ee6" },
  { 157, 124, 216, "9d7cd8" },
  { 68, 157, 171, "449dab" },
  { 39, 161, 185, "27a1b9" },
  { 42, 195, 222, "2ac3de" },
  { 255, 0, 124, "ff007c" },
}
local function rgb(h) return { tonumber(h:sub(1, 2), 16), tonumber(h:sub(3, 4), 16), tonumber(h:sub(5, 6), 16) } end
-- Colours that are not in the list move the way the nearest listed ones moved.
local function shift(hex)
  local p, sum, move = rgb(hex:sub(2)), 0, { 0, 0, 0 }
  for _, m in ipairs(map) do
    local d, to = 0, rgb(m[4])
    for i = 1, 3 do d = d + (p[i] - m[i]) ^ 2 end
    if d == 0 then return "#" .. m[4] end
    local w = 1 / d ^ 1.5
    sum = sum + w
    for i = 1, 3 do move[i] = move[i] + w * (to[i] - m[i]) end
  end
  for i = 1, 3 do p[i] = math.max(0, math.min(255, math.floor(p[i] + move[i] / sum + 0.5))) end
  return ("#%02x%02x%02x"):format(p[1], p[2], p[3])
end
local function all(t)
  for k, v in pairs(t) do
    if type(v) == "table" then all(v) elseif type(v) == "string" and v:match("^#%x%x%x%x%x%x$") then t[k] = shift(v) end
  end
  return t
end
local ok, colors = pcall(require, "tokyonight.colors")
if not ok then return end
for _, style in ipairs({ "night", "storm", "moon" }) do
  colors.styles[style] = function(opts)
    local p = require("tokyonight.colors." .. style)
    return all(vim.deepcopy(type(p) == "function" and p(opts) or p))
  end
end
if (vim.g.colors_name or ""):match("^tokyonight") then vim.cmd.colorscheme(vim.g.colors_name) end
