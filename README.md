# dev_LsTweeks
Development workspace for L's Tweeks, a World of Warcraft Retail addon.

**WoW just updated?** Start with [When WoW Retail Updates](#when-wow-retail-updates).


## Table of Contents
- [Downloads](#downloads)
- [Repository Layout](#repository-layout)
- [Development](#development)
  - [Starting a Development Session](#starting-a-development-session)
  - [Live Development and Testing](#live-development-and-testing)
  - [When WoW Retail Updates](#when-wow-retail-updates)
  - [Routine Validation](#routine-validation)
  - [Investigating Lua Errors](#investigating-lua-errors)
  - [Foundation Updates](#foundation-updates)
  - [Preparing a Release](#preparing-a-release)


## Downloads
For the published version, see [downloads and installation](LsTweeks/ADDON_GUIDE.md#installation). The [development TOC](LsTweeks/LsTweeks.toc) can show a newer addon version or support a newer client while testing is underway. See the [changelog](LsTweeks/CHANGELOG.md) for changes.


## Repository Layout
Only the inner [LsTweeks/](LsTweeks/) folder belongs in the game's `Interface/AddOns/` directory.

| Layer | What belongs here |
| --- | --- |
| `dev_foundation` (separate repository) | Shared guidelines, templates, reusable tools and their regression tests. Maintain reusable fixes here so other projects can adopt them. |
| `dev_LsTweeks` (this repository) | [internal_dev/](internal_dev/) holds local copies of selected tools, project configuration, tests, [project memory](internal_dev/working_docs/proj_mem/), [patch reviews](internal_dev/working_docs/update_reviews/) and packaging scripts. [releases/](releases/) holds verified ZIPs and rollback versions. |
| [LsTweeks/](LsTweeks/) (installable addon) | Runtime code, required libraries and media, the TOC, [player guide](LsTweeks/ADDON_GUIDE.md), [changelog](LsTweeks/CHANGELOG.md), [license](LsTweeks/LICENSE), [credits](LsTweeks/sources.md) and required distribution records. |

The local tools work without a foundation checkout. Git ignores the Blizzard API source and generated annotations under `internal_dev/tests_tools/.wow-api-source/` and disposable reports under `internal_dev/scratch/`. These stay on the development machine and outside the addon ZIP.


## Development
Run these commands in PowerShell 7 from the repository root. See the [command reference](internal_dev/working_docs/proj_mem/code_map.md#fast-commands) for additional options.

| Task | Command |
| --- | --- |
| Start a session | `.\internal_dev\agent-start.ps1` |
| Assess a Retail update | `.\internal_dev\check_wow_update.ps1` |
| Repeat the assessment with cached references | `.\internal_dev\check_wow_update.ps1 -Offline` |
| Check changed files and affected tests | `.\internal_dev\tests_tools\check_fast.ps1 -Changed` |
| Run all headless Lua suites | `.\internal_dev\tests_tools\check_fast.ps1 -Changed -AllTests` |


### Starting a Development Session
Run `agent-start.ps1` first. It reports the working tree, compatibility target, cached API and policy status, and foundation changes. Startup is read-only and works offline. A matching cached reference alone cannot tell you whether Blizzard has shipped a newer build.


### Live Development and Testing
In this workspace, a Windows junction links the game's `Interface/AddOns/LsTweeks` directory to the inner [LsTweeks/](LsTweeks/) folder. Edit the source here and use `/reload` in game. Initial installation changes may require a client restart. Keep development files outside the addon folder.


### When WoW Retail Updates
Run the assessment after a Retail patch or interface change. Also run it when a hotfix affects an API or Blizzard UI component the addon uses, or when new errors suggest a compatibility issue.

```powershell
.\internal_dev\check_wow_update.ps1
```

1. **Read the results.** Open `summary.txt` in the timestamped folder printed at the end of the run. Use `changes.json` to inspect API and UI changes and possible addon callers. The assessment also checks version consistency, bundled libraries, foundation changes, release policies, Lua tests and LuaLS.
2. **Review the findings.** Open the matching [patch review](internal_dev/working_docs/update_reviews/). The first run creates a draft for a new patch. Later runs preserve your notes. Record required fixes, deferred decisions and any checks that failed or could not run.
3. **Decide what to change.** The assessment leaves addon code, compatibility declarations and version numbers untouched. After approving and applying changes, rerun affected checks and complete [in-game acceptance](internal_dev/working_docs/ToDo/retail_acceptance.md) before packaging.

The check fetches updates into Git and tests a pending candidate separately. Your editor and normal API lookups keep using the active reference. Use `-Offline` to replay a completed refresh. Only after review, follow [Accepting a reference](internal_dev/working_docs/update_reviews/update_workflow.md#accepting-a-reference) to promote the exact candidate.

**Coding agent prompt**
> WoW Retail has updated. Run the Retail update workflow and report required fixes, recommendations and pending in-game checks before changing the addon.


### Routine Validation
Use `check_fast.ps1 -Changed` during development. Add `-AllTests` when a change affects several modules or its impact is uncertain. Check combat behavior, taint and visual layout in the game client.


### Investigating Lua Errors
Save a sanitized error export in the [error inbox](internal_dev/working_docs/ToDo/new_issue.txt). This file is tracked by Git. Keep private details out of it and preserve any unprocessed report.

```powershell
.\internal_dev\tests_tools\condense_lua_errors.ps1 -Path .\internal_dev\working_docs\ToDo\new_issue.txt
```

**Coding agent prompt**
> Condense the Lua error inbox, identify the affected module and explain what the stack traces establish. Recommend the smallest test that would confirm the cause.


### Foundation Updates
If startup reports foundation changes, review the affected tools and guidance against local requirements. The notice is advisory. Follow the [foundation review process](internal_dev/working_docs/proj_mem/project.md#workflow) before adopting changes or advancing the checkpoint.

**Coding agent prompt**
> Review the pending dev_foundation changes for LsTweeks. Identify what is already covered, what to adopt and what to defer. Preserve local overrides.


### Preparing a Release
Follow the [release routine](internal_dev/tests_tools/packaging/package_me.md#release-routine). Match the TOC, changelog and [working release checklist](LsTweeks/release_tests_asrun.md). Complete the required pre-packaging checks, including in-game acceptance, before [building the ZIP](internal_dev/tests_tools/packaging/package_me.md#build). Verify the archive and finalize its test record before distribution.

See the [public release procedure](internal_dev/tests_tools/packaging/public_release.md) for licensing, publication and CurseForge submission.
