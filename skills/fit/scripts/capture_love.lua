-- Record what a LOVE game draws, for check_layout.py. Load it in a check run only, never in a release.
--   local fit = require("capture_love")
--   fit.start("shop/ko/empty", {screen = "shop/ko"})
--   fit.box("buy", "button", x, y, w, h, {group = "footer", fixed = true})   -- where the button is drawn
--   fit.stop()                      -- after the frame is drawn
--   fit.save("views.json")          -- in the save folder. fit.json() returns the text instead
local M = {views = {}}
local current, original

local function point(x, y)
  return love.graphics.transformPoint(x, y)
end

local function rect(x, y, w, h)
  local x1, y1 = point(x, y)
  local x2, y2 = point(x + w, y + h)
  local function r(n) return math.floor(n * 100 + 0.5) / 100 end
  return {r(math.min(x1, x2)), r(math.min(y1, y2)), r(math.abs(x2 - x1)), r(math.abs(y2 - y1))}
end

local function plain(text)
  if type(text) ~= "table" then return tostring(text) end
  local out = {}
  for _, part in ipairs(text) do if type(part) ~= "table" then out[#out + 1] = tostring(part) end end
  return table.concat(out)
end

local function record(text, font, x, y, limit, align, sx, sy, ox, oy)
  if not current then return end
  text = plain(text)
  if not text:find("%S") then return end
  sx, sy, ox, oy = sx or 1, sy or sx or 1, ox or 0, oy or 0
  local width, lines
  if limit then width, lines = font:getWrap(text, limit)
  else
    lines = {}
    for line in (text .. "\n"):gmatch("(.-)\n") do lines[#lines + 1] = line end
    width = font:getWidth(text)
  end
  local shift = 0
  if limit and align == "center" then shift = (limit - width) / 2 elseif limit and align == "right" then shift = limit - width end
  local height = (#lines - 1) * font:getHeight() * font:getLineHeight() + font:getHeight()
  local _, scale0 = point(0, 0)
  local _, scale1 = point(0, 1)
  local entry = {text = rect(x + (shift - ox) * sx, y - oy * sy, width * sx, height * sy), source = text, lines = lines,
    font = math.floor(font:getHeight() * sy * math.abs(scale1 - scale0) * 100 + 0.5) / 100}
  local cx, cy, cw, ch = love.graphics.getScissor()
  if cx then entry.clip = {cx, cy, cw, ch} end
  current.texts[#current.texts + 1] = entry
end

function M.start(name, options)
  assert(not current, "stop the current view first")
  options = options or {}
  local w, h = love.graphics.getDimensions()
  current = {view = name, screen = options.screen, windows = options.windows, expected = options.expected,
    bounds = {0, 0, w, h}, boxes = {}, texts = {}, layer = nil}
  original = {print = love.graphics.print, printf = love.graphics.printf}
  love.graphics.print = function(text, a, ...)
    if type(a) == "userdata" then
      local x, y, _, sx, sy, ox, oy = ...
      record(text, a, x or 0, y or 0, nil, nil, sx, sy, ox, oy)
    else
      local y, _, sx, sy, ox, oy = ...
      record(text, love.graphics.getFont(), a or 0, y or 0, nil, nil, sx, sy, ox, oy)
    end
    return original.print(text, a, ...)
  end
  love.graphics.printf = function(text, a, ...)
    if type(a) == "userdata" then
      local x, y, limit, align, _, sx, sy, ox, oy = ...
      record(text, a, x, y, limit, align, sx, sy, ox, oy)
    else
      local y, limit, align, _, sx, sy, ox, oy = ...
      record(text, love.graphics.getFont(), a, y, limit, align, sx, sy, ox, oy)
    end
    return original.printf(text, a, ...)
  end
end

-- Everything drawn after this belongs to the named window. nil goes back to the page.
function M.layer(name)
  if current then current.layer = name; current.boxes[#current.boxes + 1] = {layer = name, marker = true, at = #current.texts} end
end

function M.box(id, role, x, y, w, h, options)
  if not current then return end
  options = options or {}
  current.boxes[#current.boxes + 1] = {id = id, role = role, box = rect(x, y, w, h), group = options.group,
    fixed = options.fixed, pad = options.pad, base_font = options.base_font, layer = current.layer}
end

local function inside(text, box)
  local cx, cy = text[1] + text[3] / 2, text[2] + text[4] / 2
  return cx >= box[1] and cx <= box[1] + box[3] and cy >= box[2] and cy <= box[2] + box[4]
end

function M.stop()
  assert(current, "no view was started")
  love.graphics.print, love.graphics.printf = original.print, original.printf
  local items, marks = {}, {}
  for _, box in ipairs(current.boxes) do
    if box.marker then marks[#marks + 1] = box else items[#items + 1] = box end
  end
  local count = #items
  for index, text in ipairs(current.texts) do
    local layer
    for _, mark in ipairs(marks) do if mark.at < index then layer = mark.layer end end
    local best
    for i = 1, count do
      local item = items[i]
      if item.layer == layer and not item.text and inside(text.text, item.box)
        and (not best or item.box[3] * item.box[4] < best.box[3] * best.box[4]) then best = item end
    end
    if best then
      for key, value in pairs(text) do best[key] = value end
    else
      -- Unmarked text is checked for overlap and wrapping. Its size only separates roles.
      text.id, text.role, text.box, text.layer = "text " .. index .. ": " .. text.source:gsub("\n", " "), "text " .. text.font, text.text, layer
      items[#items + 1] = text
    end
  end
  M.views[#M.views + 1] = {view = current.view, screen = current.screen, windows = current.windows,
    expected = current.expected, bounds = current.bounds, items = items}
  current = nil
end

local function encode(value)
  if type(value) == "string" then
    return '"' .. value:gsub('[%c"\\]', function(c) return string.format("\\u%04x", c:byte()) end) .. '"'
  elseif type(value) ~= "table" then return tostring(value) end
  local out = {}
  if #value > 0 or next(value) == nil then
    for _, child in ipairs(value) do out[#out + 1] = encode(child) end
    return "[" .. table.concat(out, ",") .. "]"
  end
  for key, child in pairs(value) do out[#out + 1] = encode(key) .. ":" .. encode(child) end
  table.sort(out)
  return "{" .. table.concat(out, ",") .. "}"
end

function M.json() return encode(M.views) end

function M.save(name) assert(love.filesystem.write(name, M.json())) end

return M
