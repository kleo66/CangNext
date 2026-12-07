-- CangNext rank filter; no typing history is saved or transmitted.
local data = require('cangnext_hk_frequency')
local compat = require('cangnext_cangjie3_aliases')
local preferred = { ['台'] = {'灣'}, ['臺'] = {'灣'}, ['點'] = {'解', '樣', '算'} }

local function single(text) return utf8.len(text) == 1 end
local function han(text)
  if not single(text) then return false end
  local n = utf8.codepoint(text)
  return (n >= 0x3400 and n <= 0x9fff) or (n >= 0xf900 and n <= 0xfaff)
      or (n >= 0x20000 and n <= 0x323af) or n == 0x3007
end

local function filter(translation, env)
  local ctx = env.engine.context
  local raw = ctx.input or ''
  local length = #raw
  -- Preserve symbol, reverse-lookup and punctuator pathways. Ordinary Cangjie
  -- codes do not guess unrelated phrases when typing a partial or invalid code.
  local direct = raw:match('^[a-z]+$') ~= nil and not raw:match('^z') and not raw:match('^yyy')
  local items = {}
  local first, predictive = true, false
  local extended = ctx:get_option('extended_charset')
  -- Single-key streams must remain lazy. CJ3's rare alias on N must not
  -- force eager enumeration of thousands of CJ5 words when it is hidden.
  local rank_exact = false
  if direct and length >= 2 then
    for _, alias in ipairs(compat.exact[raw] or {}) do
      if alias[2] or extended then rank_exact = true; break end
    end
  end
  local streamed = {}
  for cand in translation:iter() do
    if first then predictive = cand.type == 'prediction'; first = false end
    if predictive or (direct and (length == 2 or rank_exact)) then
      items[#items+1] = cand
    elseif direct then
      if cand.start == 0 and cand._end == length and han(cand.text) then
        local completed = cand.type == 'completion' or cand.comment:sub(1,1) == '~'
        if (not completed or length <= 2 or extended or data.common[cand.text]) and not streamed[cand.text] then
          streamed[cand.text] = true
          yield(cand)
        end
      end
    else yield(cand) end
  end
  if #items == 0 then return end

  if predictive then
    local last = ctx.commit_history:back()
    local head = last and last.text or nil
    local explicit = head and preferred[head] or {}
    local ranked = head and data.predictions[head] or {}
    local emitted, by_text = {}, {}
    for _, cand in ipairs(items) do by_text[cand.text] = cand end
    local function offer(text)
      if not emitted[text] then
        yield(by_text[text] or Candidate('prediction', items[1].start, items[1]._end, text, ''))
        emitted[text] = true
      end
    end
    for _, text in ipairs(explicit) do offer(text) end
    for _, text in ipairs(ranked) do offer(text) end
    for _, cand in ipairs(items) do if single(cand.text) then offer(cand.text) end end
    for _, cand in ipairs(items) do offer(cand.text) end
    return
  end

  -- Keep exact characters regardless of frequency; two-key completions rank
  -- by the blended HK/general frequency. Longer incomplete codes offer only
  -- common real characters unless the user explicitly chose extended charset.
  local exact, chars = {}, {}
  local has_alias = false
  for i, cand in ipairs(items) do
    if cand.start == 0 and cand._end == length and han(cand.text) then
      local completed = cand.type == 'completion' or cand.comment:sub(1,1) == '~'
      if not completed then
        exact[#exact+1] = {cand=cand, order=i, weight=data.weights[cand.text] or 0}
        if cand.type == 'kl_cangjie3' then has_alias = true end
      elseif length <= 2 or extended or data.common[cand.text] then
        chars[#chars+1] = {cand=cand, order=i, weight=data.weights[cand.text] or 0}
      end
    end
  end
  if length == 2 then
    table.sort(chars, function(a,b)
      if a.weight == b.weight then return a.order < b.order end
      return a.weight > b.weight
    end)
  end
  -- If both generations have an exact character for this code, prefer the
  -- more common character; otherwise retain the original CJ5 exact ordering.
  if has_alias then
    table.sort(exact, function(a,b)
      if a.weight == b.weight then return a.order < b.order end
      return a.weight > b.weight
    end)
  end
  local emitted = {}
  local function offer(cand)
    if not emitted[cand.text] then yield(cand); emitted[cand.text] = true end
  end
  for _, item in ipairs(exact) do offer(item.cand) end
  for _, item in ipairs(chars) do offer(item.cand) end
end

return filter
