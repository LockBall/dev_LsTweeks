# Retail in-game acceptance
Use a fresh copy of these scenarios for each candidate. Record the build, addon version, results and failures in the matching [patch review](../update_reviews/update_workflow.md). Keep the release checklist as the distribution record. Archive error exports through the error-batch workflow.


## Table of Contents
- [1. Gameplay](#1-gameplay)
- [2. ChatCopySghetti](#2-chatcopysghetti)


## 1. Gameplay
- [ ] **a** Fresh reload with script errors enabled. Confirm the interface declared by the candidate with `/dump (select(4, GetBuildInfo()))`, current candidate addon version against the TOC, and `/lst status`. Report a differing client build before claiming acceptance.
- [ ] **b** Preset Auras: Short, Static / Long, Timed, and Debuffs in Icon/Bar modes; apply, refresh, expire, and cancel supported buffs; exercise combat entry/exit, OOC fade, native hover, growth, mode switches OOC, and frame/module disable plus reload. Confirm no duplicate modes, stale swipes, invisible hitboxes, or blocked actions.
- [ ] **c** CDM: Essential, Utility, Tracked Buffs, and Tracked Bars in Aura/Cooldown and Icon/Bar modes. Exercise active-Aura-to-cooldown handoff, cooldown start/finish in combat, charge changes, settings reorder/category moves, and specialization changes OOC. Confirm order, overlay placement, timer cleanup, and no errors.
- [ ] **d** Player Frame: portrait combat text suppression, low-health visibility, OOC delay/fade, combat re-entry during fade, and module disable/restore.
- [ ] **e** Objectives: auto-collapse/manual expand, section counts, background/position, combat-deferred settings, and scenario/world-event updates. Exercise tracker expand/collapse and subsequent objective progress; confirm no delayed Scenario secret-value errors. Existing visibility-only layout gaps are a known limitation, not a new acceptance criterion.
- [ ] **f** Vigor: mounted flight, charge spend/recharge, full-charge fade, landing, ridealong, and race state. Audio: replacement previews, Original restoration, enabled situations, and module disable restoration.
- [ ] **g** After normal combat/gameplay, check world-map POIs, world quests, and other widget-bearing tooltips for delayed contamination. Keep the default tooltip route; the separate native tooltip experiment is not needed for this compatibility update.
- [ ] **h** Minimap launcher — open settings, drag the icon, toggle visibility and reload. Check saved placement and visibility.


## 2. ChatCopySghetti
- [ ] **a** Reload, confirm the candidate version and `/lst status ChatCopySghetti`. Check the new sidebar page, shared controls/reset, and Settings Module Enabler at representative UI scales. Test with ChatCopyPaste disabled first to avoid overlapping buttons. Compare it separately if needed.
- [ ] **b** Copy from the main tab, another tab, an undocked tab, and a newly opened whisper window. Confirm only the chosen retained history is exported, the exact line cap, chronological order, empty history, and one combined skipped-line total, including history/output limits and unreadable lines. Combat log is deliberately unsupported.
- [ ] **c** Confirm channel/message colors and inline item/player colors match chat inside the copy interface, including text after colored links and the next message. Paste into an external editor: long visually wrapped text, intentional multiline/blank lines, Unicode, colored messages, item/player links, textures/atlases, timestamps, and localized plural text. Compare actual LF/encoded newline behavior and bracket toggle. Report residual markup rather than adding ad hoc replacements.
- [ ] **d** Test Select All/manual selection, Ctrl+C, scrolling a large export, Escape/Close, popup dragging, bottom-right resizing/reflow, repeated exports, reset, reload, and disable/re-enable. Confirm size/position survive close and reload, stay reachable after screen/UI-scale changes, and reset to the default centered layout. Closed/disabled exports must clear their text; no stale focus or invisible hitbox may remain.
- [ ] **e** Enter combat with export open. Confirm popup cleanup, blocked new exports, no protected-action errors, and correct resume after combat. Exercise unreadable/private-name history without inspecting or reconstructing restricted values.
