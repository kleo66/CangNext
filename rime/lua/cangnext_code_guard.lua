-- Strict ordinary Cangjie input. No text leaves the IME or gets logged.
local prefixes = require('cangnext_valid_prefixes')
local M = {}

local function load_beep()
  if package.config:sub(1,1) ~= '\\' or not rime_api.get_user_data_dir then return nil end
  local root = rime_api.get_user_data_dir() .. '/lua/'
  for _, arch in ipairs({'x64','arm64','x86'}) do
    local ok, fn = pcall(package.loadlib, root .. 'cangnext-beep-' .. arch .. '.dll', 'CangNextBeep')
    if ok and type(fn) == 'function' then return fn end
  end
  return nil
end

function M.init(env)
  env.beep = load_beep()
  env.engine.context:set_property('_cangnext_beep_available', env.beep and '1' or '0')
end

local function beep(env)
  if env.beep then pcall(env.beep) end
end

local function clear_without_prediction(ctx)
  local had_prediction = ctx:get_option('prediction')
  if had_prediction then ctx:set_option('prediction', false) end
  ctx:clear()
  if had_prediction then ctx:set_option('prediction', true) end
end

function M.func(key, env)
  local ctx = env.engine.context
  if ctx:get_option('ascii_mode') or key:release() or key:ctrl() or key:alt()
      or key:super() or key:shift() then return 2 end
  local raw = ctx.input or ''
  local code = key.keycode

  -- Space selects a real candidate; it must never commit raw Cangjie letters.
  if code == 32 and raw:match('^[a-z]+$') then
    local cand = ctx:get_selected_candidate()
    if not cand or cand.type == 'raw' or cand.type == 'fallback' then
      beep(env)
      clear_without_prediction(ctx)
      return 1
    end
    return 2
  end

  if code < 97 or code > 122 or not raw:match('^[a-z]*$') then return 2 end
  local caret = ctx.caret_pos
  local next_code = raw:sub(1,caret) .. string.char(code) .. raw:sub(caret+1)
  -- Valid symbol codes are included in the prefix index; reverse lookup and
  -- punctuation have their own segment types and do not enter this branch.
  if prefixes[next_code] then return 2 end
  beep(env)
  return 1  -- consume the invalid key, without inserting it or committing text
end

return M
