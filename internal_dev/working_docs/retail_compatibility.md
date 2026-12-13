# WoW Retail compatibility
Track issues across builds. Keep each finding’s ID and first affected build when moving it between sections. See the [update workflow](update_reviews/update_workflow.md) for commands and the [release checklist](../../LsTweeks/release_tests_asrun.md) for distribution approval.


## Table of Contents
- [Current status](#current-status)
- [Open investigations](#open-investigations)
- [Required changes](#required-changes)
- [Pending in-game verification](#pending-in-game-verification)
  - [1. Gameplay](#1-gameplay)
- [Deferred decisions](#deferred-decisions)
- [Resolved](#resolved)
- [Completed Verification](#completed-verification)
  - [1. Gameplay results](#1-gameplay-results)
  - [2. ChatCopySghetti](#2-chatcopysghetti)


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
Record failures under the relevant finding ID. Move finished checks to [Completed Verification](#completed-verification) with their original IDs. Move them back here if a change invalidates their results. Archive error exports through the [error workflow](proj_mem/code_map.md#fast-commands).

### 1. Gameplay
- [ ] **a** Fresh reload with script errors enabled. Confirm the interface declared by the candidate with `/dump (select(4, GetBuildInfo()))`, current candidate addon version against the TOC, and `/lst status`. Report a differing client build before claiming acceptance.
- [ ] **b** Preset Auras: Short, Static / Long, Timed, and Debuffs in Icon/Bar modes; apply, refresh, expire, and cancel supported buffs; exercise combat entry/exit, OOC fade, native hover, growth, mode switches OOC, and frame/module disable plus reload. Confirm no duplicate modes, stale swipes, invisible hitboxes, or blocked actions.
- [ ] **c** CDM: Essential, Utility, Tracked Buffs, and Tracked Bars in Aura/Cooldown and Icon/Bar modes. Exercise active-Aura-to-cooldown handoff, cooldown start/finish in combat, charge changes, settings reorder/category moves, and specialization changes OOC. Confirm order, overlay placement, timer cleanup, and no errors.
- [ ] **d** Player Frame: portrait combat text suppression, low-health visibility, OOC delay/fade, combat re-entry during fade, and module disable/restore.
- [ ] **e** Objectives: auto-collapse/manual expand, section counts, background, border and overlay order during combat and after tracker updates, position, combat-deferred settings, and scenario/world-event updates. Exercise tracker expand/collapse and subsequent objective progress; confirm no delayed Scenario secret-value errors. Existing visibility-only layout gaps are a known limitation, not a new acceptance criterion.
- [ ] **f** Vigor: mounted flight, charge spend/recharge, full-charge fade, landing, ridealong, and race state. Audio: replacement previews, Original restoration, enabled situations, and module disable restoration.


## Deferred decisions
- **R3 · 12.1.7.71423 · Ranked group buffs.** Revisit when Forever development starts, Retail changes the relevant API, the addon gains group-buff filtering or a wrong-rank issue appears. See [Forever tests](ToDo/wow_forever_support.md). Blizzard’s `GroupBuffFilter.lua` uses the persistent `spellID` for hidden buffs and alerts, supplied name and icon for display, and `displaySpellID` for the tooltip. That field selects the highest known rank or the lowest if none is known. LsTweeks reads `CooldownViewerCooldown`, which lacks this field. Keep the override or base spell for cooldowns in `af_scan.lua` and linked IDs for native matching in `af_managed_cdm.lua`.
- **R4 · 12.1.7.71423 · Release tooling.** The foundation review of 31 paths from `2020fe28` to `db3d54bf` retained project-specific tools. Before adopting the [policy writer changes](proj_mem/foundation_review.json), test linked paths, pre-existing staging files and normal atomic replacement.


## Resolved
- **R7 · ChatCopySghetti inline colors.** Checks 2c 1–5 and 2c 19 passed, including repeated RareScanner alerts. The exporter separates consecutive colors even when a message has no RGB values. The tested build was not recorded.
- **R5 · 12.1.5.70575 · Interface 120105.** The addon did not use the removed AuraButton aliases or changed removal arguments. Keep combat verification under R1.
- **R6 · 12.1.7.71423 · Interface 120107.** Both chat window hooks and `GetMessageInfo` remained available. The indirect `C_PlayerInfo.GetName` match was unrelated. No Lua migration was required. Runtime checks remain open above.


## Completed Verification
### 1. Gameplay results
<details>
<summary>Show 2 completed checks (1g–1h)</summary>

- [x] **g** World-map POIs, world quests and other widget tooltips — no delayed tooltip issues reported over an extended period of normal play. Exact build, addon version and individual tooltip coverage were not recorded. Keep the default tooltip route.
- [x] **h** Minimap launcher — opening settings, dragging, visibility and saved placement after reload passed per user report. Tested build and addon version were not supplied.

</details>


### 2. ChatCopySghetti
<details>
<summary>Show 65 completed checks and test commands</summary>

- **a** Startup and settings. Start with ChatCopyPaste disabled so its button stays out of the way. Compare separately if needed.
  - [x] **1.** Run `/reload` and confirm the expected LsTweeks version loaded.
  - [x] **2.** Run `/lst status ChatCopySghetti` and confirm the module is enabled.
  - [x] **3.** Click ChatCopySghetti in the sidebar and confirm its settings page opens.
  - [x] **4.** Compare the example with the button beside chat. The gold icon, border and background should match.
  - [x] **5.** Check that the instructions fit above the controls without overlapping them.
  - [x] **6.** Toggle Keep Link Brackets and confirm the checkbox changes state.
  - [x] **7.** Move the Recent Lines slider and confirm the displayed number updates.
  - [x] **8.** Change Popup BG and confirm the open copy window updates.
  - [x] **9.** Reset the module and confirm the settings controls show their defaults.
  - [x] **10.** Use Settings Module Enabler to disable ChatCopySghetti. Confirm its settings lock.
  - [x] **11.** Re-enable ChatCopySghetti and confirm its settings unlock.
- **b** Chat tabs and history
  - [x] **1.** Copy from General.
  - [x] **2.** Copy from Loot.
  - [x] **3.** Copy from an undocked tab.
  - [x] **4.** Confirm the copy button is hidden on the Combat Log tab.
  - [x] **5.** Copy from a newly opened whisper window.
  - [x] **6.** Confirm the export contains only messages from the selected tab.
  - [x] **7.** Check that messages appear oldest to newest.
  - [x] **8.** Set Recent Lines to 25. On a tab with more than 25 short, readable messages, confirm only the newest 25 appear.
  - [x] **9.** Copy from an empty tab and confirm the popup shows no text from a previous export.
  - [x] **10.** Check that the popup shows one skipped-line total for messages excluded by the history limit, output size limit or unreadable text. See 2f for automated coverage of unreadable text.
- **c** Text and colors
  - **Compare the copy window with chat**
    - [x] **1.** Check that messages match their channel colors.
    - [x] **2.** Check that linked items keep their colors.
    - [x] **3.** Check that linked player names keep their colors.
    - [x] **4.** Check that text after a link returns to the message color.
    - [x] **5.** Check that the next message starts in its own color.
  - **Paste into a plain text editor** such as Notepad. Report any visible formatting codes.
    - [x] **6.** A long message that wrapped in chat pastes as one line. Turn off word wrap in the editor to check.
    - [x] **7.** Intentional line breaks stay in place.
    - [x] **8.** Intentional blank lines stay blank.
    - [x] **9.** Run `/run print("Café, naïve, señor, Straße, Æsir — 50% ± 2°")`. Confirm the pasted text matches `Café, naïve, señor, Straße, Æsir — 50% ± 2°` exactly.
    - [x] **10.** Colored messages paste without visible color codes.
    - [x] **11.** Item links paste as readable item names.
    - [x] **12.** Player links paste as readable player names.
    - [x] **13.** Inline icons disappear without leaving image codes behind. Repeat with `/run local p=string.char(124); print("Before "..p.."TInterface\\Icons\\INV_Misc_QuestionMark:16"..p.."t After")`.
    - [x] **14.** Compare timestamps in chat and pasted text. Note any differences.
    - [x] **16.** Confirmed in-game that a WoW `|n` line break pastes as two separate lines. Repeat with `/run print("First line"..string.char(124).."nSecond line")`.
  - **Try the same link twice** and reopen the copy window after changing the setting.
    - [x] **17.** With Keep Link Brackets on, the pasted link name includes square brackets.
    - [x] **18.** With Keep Link Brackets off, the pasted link name has no square brackets.
  - **Compare repeated alerts with chat**
    - [x] **19.** Compare several RareScanner lines. Check the timestamp, green label, linked name and white “found!” on each line.
- **d** Copy window. Closing the window or disabling the module must clear the exported text.
  - [x] **1.** Click Select All and confirm the entire export is highlighted.
  - [x] **2.** Drag to select part of a message.
  - [x] **3.** Press Ctrl+C and paste into an editor. Only the selected text should appear.
  - [x] **4.** Scroll through a large export from the first line to the last.
  - [x] **5.** Press Escape to close the copy window.
  - [x] **6.** Reopen it and close it with the X.
  - [x] **7.** After closing, confirm typing no longer goes to the copy window.
  - [x] **8.** Click a control behind the closed window to check for an invisible hitbox.
  - [x] **9.** Drag the window to a new position.
  - [x] **10.** Resize it using the bottom-right grip.
  - [x] **11.** Confirm text wraps to fit the new width.
  - [x] **12.** Close and reopen. Confirm the window kept its size and position.
  - [x] **13.** Run `/reload` and reopen. Confirm the size and position still match.
  - [x] **15.** Change screen resolution and confirm the window stays reachable.
  - [x] **16.** Export from another tab repeatedly. Each export should replace the previous text.
  - [x] **17.** Disable the module with the window open. Confirm it closes.
  - [x] **18.** Confirm the disabled window captures neither keystrokes nor clicks.
  - [x] **19.** Re-enable the module and verify a fresh export works without old text.
  - [x] **20.** Reset the module and reopen the window. Confirm the default size and centered position.
- [x] **e** Combat checks passed. The open copy window closed without errors, new exports were blocked during combat and copying worked again afterward.
- [x] **f** Automated tests passed for secret text, unreadable history and private-name markup. Restricted lines were skipped and counted. No in-game reproduction was confirmed. Revisit if normal play reveals an export error or unexpected disclosure.
- [x] **g** Popup Font worked in-game with no issues reported.
- [x] **h** Verify Cancel restores the previous font.
- [x] **i** Save a font change and confirm it survives `/reload`.
- [x] **j** Reset Popup Font and save. Confirm the default chat font returns at size 14.
- [x] **k** Preview a different font and size with the copy window open. Confirm text reflows and chat colors stay intact.

</details>
