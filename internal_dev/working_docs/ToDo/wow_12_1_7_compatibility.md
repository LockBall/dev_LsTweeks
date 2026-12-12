# Retail 12.1.7 and foundation review
Reviewed 2026-12-12 against live 12.1.7.71423. LsTweeks 00.24.01 declares interface 120107 alongside earlier interfaces. In-game acceptance remains open.

## Table of Contents
- [1. Retail changes](#1-retail-changes)
- [2. Ranked spell display](#2-ranked-spell-display)
- [3. Foundation review](#3-foundation-review)
- [4. Verification](#4-verification)

## 1. Retail changes
- **a** Compared Blizzard UI source `15881d52` to `ff5f9e75`. Added 120107 to `LsTweeks.toc`. A scan for removed generated API names used in addon Lua and focused source checks found no required Lua migration.
- **b** Chat window and tracker navigation changed. Both `FCF_OpenNewWindow` and `FCF_OpenTemporaryWindow` hooks and the scrolling frame's `GetMessageInfo` remain available. Verify copy buttons after opening new tabs.
- **c** Frame strata can now be secret. In `ob_background.lua` the border and overlay pass strata directly to the setter without comparing them. The setter permits secret arguments only when untainted. No secret tracker strata were established by source review. Check both layers in combat and after tracker updates.
- **d** Blizzard's custom aura bar now forbids querying timer duration. The managed display relies on native bindings. Recheck bars, swipes, charges and the transition from an active aura to its cooldown.

## 2. Ranked spell display
- **a** Keep current cooldown IDs. In Blizzard's `CooldownViewerDocumentation.lua`, only `C_CooldownViewer.GetGroupBuffItems()` returns `GroupBuffItem`. Its `spellID` is the persistent key across ranks. Its `displaySpellID` selects the highest known rank, or the lowest rank when none is known.
- **b** In `Blizzard_CooldownViewer/GroupBuffFilter.lua`, Blizzard keys hidden buffs and visual alerts by `spellID`, displays the supplied `name` and `iconID`, and passes `displaySpellID` to the tooltip at line 142. The UnitAura documentation also describes linked ranks in hidden-buff and alert results.
- **c** LsTweeks reads `CooldownViewerCooldown` from `GetCooldownViewerCooldownInfo()`. Both source and Ketho omit `displaySpellID` from this record. In `af_scan.lua`, the effective override or base spell provides the icon, name and cooldown lookup. In `af_managed_cdm.lua`, base, override and linked spell IDs feed native aura matching. A single display rank cannot replace that set.
- **d** Defer rank-aware display to the [WoW Forever support review](wow_forever_support.md). Reopen earlier if Retail changes the relevant API, LsTweeks adds group-buff filtering, or a wrong-rank issue is reported.

## 3. Foundation review
- **a** Reviewed 31 scoped candidates in the local committed range `2020fe28..db3d54bf`. Uncommitted local-agent setup notes and sources were outside scope. No foundation snapshot was imported.
- **b** Already covered locally — separate addon payload and developer tree, public guide, as-run checklist, offline startup, ownership rules and source-first checks. The four WoW lookup and generation script changes upstream add header comments only.
- **c** Retain local routes and validators. Starter creation, workflow selection, distribution metadata and general shell setup need no addon change. The copied discovery tool lacks workflow selection, which this manifest does not use.
- **d** Deferred release-tool improvement — the foundation policy checker rejects linked staging paths and exclusively creates its temporary file. Before adopting, test pre-existing and linked staging files plus normal atomic replacement in packaging fixtures. This affects policy writes, outside Retail runtime.

## 4. Verification
- **a** Refreshed Ketho `d0b5b51f`, BlizzardInterfaceResources `e0ce0084` and FrameXML `05bdf455`. The updater now invokes WSL directly with `--exec` to preserve Windows path separators.
- **b** All 28 headless Lua suites passed. Lua syntax, regions, ownership contracts, whitespace and line endings passed. Full LuaLS/Ketho reported no problems. Offline status confirmed a matching TOC and foundation checkpoint.
- **c** Brief play revealed no reported issues. The build and coverage were unconfirmed. Confirm interface 120107 with `/dump (select(4, GetBuildInfo()))` and repeat the [existing in-game matrix](wow_12_1_5_compatibility.md#4-pending-in-game-acceptance) on this build, including the focused checks in section 1.
- **d** Complete [ChatCopySghetti acceptance](new_chat_copy.md#2-in-game-acceptance) and the [release checklist](../../../LsTweeks/release_tests_asrun.md) before packaging.
