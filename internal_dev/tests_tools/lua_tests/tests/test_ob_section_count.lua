-- Behavioral tests for Objectives section-count status, scanning, and restoration.
-- Runs under desktop Lua 5.1 against the wow_stub environment, outside the WoW LuaLS profile.
---@diagnostic disable: undefined-global


--#region FILE CONTENTS ======================================================

package.path = arg[0]:gsub("[\\/][^\\/]+$", "") .. "/../?.lua;" .. package.path
local h = require("harness")

h.load_addon("modules/objectives")

local M = h.addon.objectives

local function reset_runtime()
    h.stub.timers = {}
    QuestObjectiveTracker.Header = CreateFrame("Frame", nil, QuestObjectiveTracker)
    QuestObjectiveTracker.Header.Text = QuestObjectiveTracker.Header:CreateFontString()
    QuestObjectiveTracker.Header.Text:SetText("Quests")
    QuestObjectiveTracker.headerText = "Quests"
end

h.test("disabled module keeps count status inactive and does not scan quests", function()
    reset_runtime()
    Ls_Tweeks_DB = {
        objectives = {
            show_quest_log_count = true,
            show_tracked_achievement_count = true,
            show_quest_log_count_on_hover = true,
            show_tracked_achievement_count_on_hover = true,
        },
        modules = { objectives = false },
    }
    local scans = 0
    C_QuestLog = { GetNumQuestLogEntries = function() scans = scans + 1; return 0 end }
    M.apply_section_count()
    h.fire_event("QUEST_LOG_UPDATE")
    h.advance(h.addon.UPDATE_INTERVALS.objectives_title_event_bucket)

    local status = {}
    for _, field in ipairs(M.get_section_count_status()) do
        local key, value = field:match("^([^=]+)=(.*)$")
        status[key] = value
    end
    for _, key in ipairs({ "title_counts", "title_quest_events", "title_achievement_events",
        "title_quest_hover_only", "title_achievement_hover_only" }) do
        h.eq(status[key], "false", key .. " is inactive while the module is disabled")
    end
    h.eq(scans, 0, "disabled counts never request quest data")
    h.eq(QuestObjectiveTracker.Header.Text:GetText(), "Quests", "disabled counts leave the title unchanged")
end)

h.test("quest log event bursts coalesce and disabling restores the title", function()
    reset_runtime()
    Ls_Tweeks_DB = {
        objectives = { show_quest_log_count = true },
        modules = { objectives = true },
    }

    local get_info_calls = 0
    C_QuestLog = {
        GetNumQuestLogEntries = function() return 2 end,
        GetInfo = function(index)
            get_info_calls = get_info_calls + 1
            return { questID = index, isHeader = false, isHidden = false, isTask = false, isBounty = false }
        end,
        GetMaxNumQuestsCanAccept = function() return 35 end,
        IsWorldQuest = function() return false end,
    }

    M.apply_section_count()
    h.advance(h.addon.UPDATE_INTERVALS.next_frame)
    get_info_calls = 0

    h.fire_event("QUEST_LOG_UPDATE")
    h.fire_event("QUEST_LOG_UPDATE")
    h.fire_event("QUEST_LOG_UPDATE")
    h.advance(h.addon.UPDATE_INTERVALS.next_frame)
    h.eq(get_info_calls, 0, "event bucket has not scanned at next frame")

    h.advance(h.addon.UPDATE_INTERVALS.objectives_title_event_bucket)
    h.eq(get_info_calls, 2, "one coalesced quest scan")
    h.eq(QuestObjectiveTracker.Header.Text:GetText(), "Quests  (2 / 35)", "quest count updated")

    Ls_Tweeks_DB.modules.objectives = false
    M.set_section_count_module_enabled(false)
    h.advance(h.addon.UPDATE_INTERVALS.next_frame)
    h.eq(QuestObjectiveTracker.Header.Text:GetText(), "Quests", "disabling restores the uncounted title")
    get_info_calls = 0
    h.fire_event("QUEST_LOG_UPDATE")
    h.advance(h.addon.UPDATE_INTERVALS.objectives_title_event_bucket)
    h.eq(get_info_calls, 0, "disabled event handling does not scan quests")
end)

h.run("ob_section_count")

--#endregion FILE CONTENTS ===================================================
