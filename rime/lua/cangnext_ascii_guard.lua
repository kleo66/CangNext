-- Ensure the English mode has no active prediction composition.
-- Save and restore only the prediction on/off option, never typed text.
local M = {}

function M.init(env)
  local context = env.engine.context
  env.saved_prediction = nil
  env.connection = context.option_update_notifier:connect(function(ctx, name)
    if name ~= 'ascii_mode' then return end
    if ctx:get_option('ascii_mode') then
      if env.saved_prediction == nil then
        env.saved_prediction = ctx:get_option('prediction')
      end
      if ctx:get_option('prediction') then ctx:set_option('prediction', false) end
      if ctx:is_composing() then ctx:clear() end
    elseif env.saved_prediction ~= nil then
      local restore = env.saved_prediction
      env.saved_prediction = nil
      if ctx:get_option('prediction') ~= restore then
        ctx:set_option('prediction', restore)
      end
    end
  end)
end

function M.func(key, env)
  return 2 -- Let the native ASCII composer handle the keyboard shortcut.
end

function M.fini(env)
  if env.connection then env.connection:disconnect(); env.connection = nil end
end

return M
