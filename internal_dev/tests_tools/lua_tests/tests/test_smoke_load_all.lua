-- Smoke test: loads every addon file from the TOC into the stub environment, boots the
-- simulated client, and pokes the shared runtime paths to prove no file errors at load.
-- Runs under desktop Lua 5.1 against the wow_stub environment, outside the WoW LuaLS profile.
---@diagnostic disable: undefined-global


--#region FILE CONTENTS ======================================================

package.path = arg[0]:gsub("[\\/][^\\/]+$", "") .. "/../?.lua;" .. package.path
local h = require("harness")
local stub = h.stub

h.test("all TOC files load without error", function()
    -- Read the declaration independently of the harness TOC selector so a selector
    -- regression cannot silently omit a file from both expected and actual lists.
    local expected = {}
    for line in io.lines(h.root .. "/LsTweeks.toc") do
        local entry = line:match("^%s*(.-)%s*$")
        if entry:sub(1, 1) ~= "#" and entry:lower():match("%.lua$") then
            expected[#expected + 1] = entry:gsub("\\", "/")
        end
    end
    h.ok(#expected > 0, "TOC declares executable addon files")
    h.load_addon()
    h.eq(#h.loaded_files, #expected, "all declared Lua files load exactly once")
    for index, path in ipairs(expected) do
        h.eq(h.loaded_files[index]:gsub("\\", "/"), path,
            "TOC load order at entry " .. index)
    end
end)

h.test("Module Enabler lists modules alphabetically by display label", function()
    local modules = h.addon.FEATURE_MODULES
    for i = 2, #modules do
        local previous, current = modules[i - 1].label, modules[i].label
        h.ok(previous:lower() < current:lower(), current .. " is out of order after " .. previous)
    end
end)

h.test("boot fires ADDON_LOADED and PLAYER_ENTERING_WORLD cleanly", function()
    h.boot({})
    h.ok(Ls_Tweeks_DB.modules, "module flags table created")
    h.eq(Ls_Tweeks_DB.modules.player_frame, true, "player_frame default-enabled")
end)

h.test("embedded minimap libraries preserve launcher integration", function()
    local icon_lib = LibStub("LibDBIcon-1.0")
    local button = icon_lib:GetMinimapButton("Ls_Tweeks_Minimap")
    h.ok(button, "launcher button registered")
    h.eq(button.dataObject, h.addon.data_object, "button uses addon data object")
    local original_icon = h.addon.data_object.icon
    h.addon.data_object.icon = "Interface\\Icons\\INV_Misc_QuestionMark"
    h.eq(button.icon:GetTexture(), h.addon.data_object.icon, "LDB callback updates displayed texture")
    h.addon.data_object.icon = original_icon
    h.addon.toggle_minimap_button(false)
    h.eq(button:IsShown(), false, "hide setting hides launcher")
    h.eq(Ls_Tweeks_DB.minimap.hide, true, "hide setting is saved")
    h.addon.toggle_minimap_button(true)
    h.eq(button:IsShown(), true, "show setting restores launcher")
    h.addon.data_object.OnClick(button, "LeftButton")
    h.ok(h.addon.main_frame:IsShown(), "launcher opens settings")
    h.addon.data_object.OnClick(button, "LeftButton")
    h.eq(h.addon.main_frame:IsShown(), false, "launcher closes settings")
end)

h.test("module enable/disable round-trips through the registry", function()
    h.addon.set_module_enabled("player_frame", false)
    h.eq(h.addon.is_module_enabled("player_frame"), false, "disabled")
    h.addon.set_module_enabled("player_frame", true)
    h.eq(h.addon.is_module_enabled("player_frame"), true, "re-enabled")
end)

h.test("/lst status runs for every module without error", function()
    h.ok(SlashCmdList["LSTWEEKS"], "slash command registered")
    SlashCmdList["LSTWEEKS"]("status")
end)

h.test("/lst filtered status emits readable multiline fields", function()
    local messages = {}
    local original_print = print
    print = function(message)
        messages[#messages + 1] = tostring(message)
    end
    SlashCmdList["LSTWEEKS"]("status objectives")
    print = original_print

    local output = table.concat(messages, "\n")
    h.ok(output:find("Objectives: enabled=true\n  activation_reminder_enabled=true", 1, true),
        "the first filtered Objectives field uses a newline separator")
    h.ok(output:find("campaign_available=true\n  campaign_auto_collapse=false", 1, true),
        "every filtered Objectives field uses a newline separator")
    h.eq(output:find("Objectives: enabled=true, campaign_available=", 1, true), nil,
        "filtered Objectives output is not one comma-separated line")
end)

h.test("/lst tooltipdebug retains trace markers", function()
    local before_marker_count = #h.addon.GetTooltipDebugTrace()
    SlashCmdList["LSTWEEKS"]("tooltipdebug mark")
    h.eq(#h.addon.GetTooltipDebugTrace(), before_marker_count + 1, "tooltip marker retains earlier diagnostic events")
    h.ok(h.addon.GetTooltipDebugTrace()[#h.addon.GetTooltipDebugTrace()]:find("marker session"), "tooltip marker is visible in the trace")
end)

h.test("/lst tooltipdebug controls the reload-scoped native Aura experiment", function()
    SlashCmdList["LSTWEEKS"]("tooltipdebug native-on")
    h.eq(h.addon.IsNativeAuraTooltipTestEnabled(), true, "native experiment enabled")
    SlashCmdList["LSTWEEKS"]("tooltipdebug native-off")
    h.eq(h.addon.IsNativeAuraTooltipTestEnabled(), false, "native experiment disabled")
end)

h.test("advancing simulated time drives pending timers without error", function()
    h.advance(30)
end)

h.test("category shortcut opens and expands settings to ChatCopySghetti", function()
    local frame = h.addon.main_frame
    frame:SetCollapsed(true)
    frame:Hide()
    frame:OpenCategory(h.addon.chat_copy_sghetti.CATEGORY_NAME)
    h.ok(frame:IsShown())
    h.ok(frame.content_area:IsShown())
    h.ok(frame.tabs.ChatCopySghetti:IsShown())
    h.eq(Ls_Tweeks_DB.last_open_module, "ChatCopySghetti")
end)

h.run("smoke_load_all")

-- Informational stub diagnostics are not passing acceptance tests.
local missing_globals = {}
for name in pairs(stub.missing_globals) do missing_globals[#missing_globals + 1] = name end
table.sort(missing_globals)
if #missing_globals > 0 then
    print("        (info) globals the stub returned nil for: " .. table.concat(missing_globals, ", "))
end

--#endregion FILE CONTENTS ===================================================
