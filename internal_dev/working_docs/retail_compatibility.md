# WoW Retail compatibility
Track issues across builds. Keep each finding’s ID and first affected build when moving it between sections. See the [update workflow](update_reviews/update_workflow.md) for commands and the [release checklist](../../LsTweeks/release_tests_asrun.md) for distribution approval.


## Table of Contents
- [Current status](#current-status)
- [Open investigations](#open-investigations)
- [Required changes](#required-changes)
- [Pending in-game verification](#pending-in-game-verification)
  - [1. Gameplay](#1-gameplay)
  - [2. ChatCopySghetti](#2-chatcopysghetti)
- [Deferred decisions](#deferred-decisions)
- [Resolved](#resolved)


## Current status
<!-- retail-status:start -->
- Assessed active build 12.1.7.71423 (`ff5f9e75`) against 12.1.5.70575 (`15881d52`).
- Addon 00.24.01, interface 120107 declared.
- Project tests passed. LuaLS passed.
<!-- retail-status:end -->

**In-game acceptance is pending.** Brief play revealed no issues, but the client build and coverage were unconfirmed. Record the tested build and addon version alongside each result. A new source assessment never clears or approves these checks.


## Open investigations
- **R1 · 12.1.5.70575 · Cooldowns.** Blizzard marked cooldown setters and `Clear` protected. In 12.1.7 its custom aura bar also forbids timer-duration queries. Keep native duration bindings. Verify addon cooldown cells, swipes and handoff in combat using 1b–1c before deciding whether a fix is needed.
- **R2 · 12.1.7.71423 · Objectives.** Frame strata can be secret. In `ob_background.lua`, the border and overlay pass strata directly to a setter that accepts secret arguments only when untainted. Source review did not establish whether these frames return secret values. Check 1e for errors and incorrect layering.


## Required changes
No confirmed runtime fixes are outstanding. Move confirmed findings here with their next action.


## Pending in-game verification
Record failures under the relevant finding ID. Reopen affected checks when a change invalidates their evidence. Archive error exports through the [error workflow](proj_mem/code_map.md#fast-commands).

### 1. Gameplay
- [ ] **a** Fresh reload with script errors enabled. Confirm the interface declared by the candidate with `/dump (select(4, GetBuildInfo()))`, current candidate addon version against the TOC, and `/lst status`. Report a differing client build before claiming acceptance.
- [ ] **b** Preset Auras: Short, Static / Long, Timed, and Debuffs in Icon/Bar modes; apply, refresh, expire, and cancel supported buffs; exercise combat entry/exit, OOC fade, native hover, growth, mode switches OOC, and frame/module disable plus reload. Confirm no duplicate modes, stale swipes, invisible hitboxes, or blocked actions.
- [ ] **c** CDM: Essential, Utility, Tracked Buffs, and Tracked Bars in Aura/Cooldown and Icon/Bar modes. Exercise active-Aura-to-cooldown handoff, cooldown start/finish in combat, charge changes, settings reorder/category moves, and specialization changes OOC. Confirm order, overlay placement, timer cleanup, and no errors.
- [ ] **d** Player Frame: portrait combat text suppression, low-health visibility, OOC delay/fade, combat re-entry during fade, and module disable/restore.
- [ ] **e** Objectives: auto-collapse/manual expand, section counts, background, border and overlay order during combat and after tracker updates, position, combat-deferred settings, and scenario/world-event updates. Exercise tracker expand/collapse and subsequent objective progress; confirm no delayed Scenario secret-value errors. Existing visibility-only layout gaps are a known limitation, not a new acceptance criterion.
- [ ] **f** Vigor: mounted flight, charge spend/recharge, full-charge fade, landing, ridealong, and race state. Audio: replacement previews, Original restoration, enabled situations, and module disable restoration.
- [ ] **g** After normal combat/gameplay, check world-map POIs, world quests, and other widget-bearing tooltips for delayed contamination. Keep the default tooltip route; the separate native tooltip experiment is not needed for this compatibility update.
- [ ] **h** Minimap launcher — open settings, drag the icon, toggle visibility and reload. Check saved placement and visibility.


### 2. ChatCopySghetti
- [ ] **a** Reload, confirm the candidate version and `/lst status ChatCopySghetti`. Check the sidebar page, shared controls/reset, and Settings Module Enabler at representative UI scales. Test with ChatCopyPaste disabled first to avoid overlapping buttons. Compare it separately if needed.
- [ ] **b** Copy from the main tab, another tab, an undocked tab, and a newly opened whisper window. Confirm only the chosen retained history is exported, the exact line cap, chronological order, empty history, and one combined skipped-line total, including history/output limits and unreadable lines. Combat log is deliberately unsupported.
- [ ] **c** Confirm channel/message colors and inline item/player colors match chat inside the copy interface, including text after colored links and the next message. Paste into an external editor: long visually wrapped text, intentional multiline/blank lines, Unicode, colored messages, item/player links, textures/atlases, timestamps, and localized plural text. Compare actual LF/encoded newline behavior and bracket toggle. Report residual markup rather than adding ad hoc replacements.
- [ ] **d** Test Select All/manual selection, Ctrl+C, scrolling a large export, Escape/Close, popup dragging, bottom-right resizing/reflow, repeated exports, reset, reload, and disable/re-enable. Confirm size/position survive close and reload, stay reachable after screen/UI-scale changes, and reset to the default centered layout. Closed/disabled exports must clear their text; no stale focus or invisible hitbox may remain.
- [ ] **e** Enter combat with export open. Confirm popup cleanup, blocked new exports, no protected-action errors, and correct resume after combat. Exercise unreadable/private-name history without inspecting or reconstructing restricted values.


## Deferred decisions
- **R3 · 12.1.7.71423 · Ranked group buffs.** Revisit when Forever development starts, Retail changes the relevant API, the addon gains group-buff filtering or a wrong-rank issue appears. See [Forever tests](ToDo/wow_forever_support.md). Blizzard’s `GroupBuffFilter.lua` uses the persistent `spellID` for hidden buffs and alerts, supplied name and icon for display, and `displaySpellID` for the tooltip. That field selects the highest known rank or the lowest if none is known. LsTweeks reads `CooldownViewerCooldown`, which lacks this field. Keep the override or base spell for cooldowns in `af_scan.lua` and linked IDs for native matching in `af_managed_cdm.lua`.
- **R4 · 12.1.7.71423 · Release tooling.** The foundation review of 31 paths from `2020fe28` to `db3d54bf` retained project-specific tools. Before adopting the [policy writer changes](proj_mem/foundation_review.json), test linked paths, pre-existing staging files and normal atomic replacement.


## Resolved
- **R5 · 12.1.5.70575 · Interface 120105.** The addon did not use the removed AuraButton aliases or changed removal arguments. Keep combat verification under R1.
- **R6 · 12.1.7.71423 · Interface 120107.** Both chat window hooks and `GetMessageInfo` remained available. The indirect `C_PlayerInfo.GetName` match was unrelated. No Lua migration was required. Runtime checks remain open above.
