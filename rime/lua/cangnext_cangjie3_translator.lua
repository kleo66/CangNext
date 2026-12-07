-- Verified Cangjie 3 aliases, independently compiled from the public table.
local data = require('cangnext_cangjie3_aliases')
local roots = {'日','月','金','木','水','火','土','竹','戈','十','大','中','一','弓','人','心','手','口','尸','廿','山','女','田','難','卜'}

local function root_string(code)
  return (code:gsub('[a-y]', function(c) return roots[c:byte()-96] end))
end

local function translator(input, seg, env)
  local ctx = env.engine.context
  if ctx:get_option('ascii_mode') or not seg:has_tag('abc') then return end
  if seg.start ~= 0 or seg._end ~= #ctx.input or input ~= ctx.input then return end
  if not input:match('^[a-y]+$') or #input > 5 or input:match('^yyy') then return end
  local extended = ctx:get_option('extended_charset')
  local preedit = input .. ' （' .. root_string(input) .. '）'
  for _, entry in ipairs(data.exact[input] or {}) do
    if entry[2] or extended then
      local cand = Candidate('kl_cangjie3', seg.start, seg._end, entry[1], '倉三')
      cand.preedit = preedit
      yield(cand)
    end
  end
  if #input == 2 then
    for _, entry in ipairs(data.prefixes[input] or {}) do
      local cand = Candidate('completion', seg.start, seg._end, entry[1], '~' .. root_string(entry[2]))
      cand.preedit = preedit
      yield(cand)
    end
  end
end

return translator
