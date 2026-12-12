# LsTweeks Release Tests As-Run
Release version: 00.24.01
Record status: IN PROGRESS
Started: 2026-12-12

## Table of Contents
- [Completion Date](#completion-date)
- [Intent](#intent)
- [Checks and Results](#checks-and-results)
  - [1. Version and Requirements Review](#1-version-and-requirements-review)
  - [2. Licensing](#2-licensing)
    - [Addon and asset licensing](#addon-and-asset-licensing)
    - [Library Baseline Review](#library-baseline-review)
  - [3. Project Specific](#3-project-specific)
    - [Release acceptance](#release-acceptance)
    - [Gameplay coverage](#gameplay-coverage)
    - [Final Pre-Packaging Checks](#final-pre-packaging-checks)
  - [4. Blizzard](#4-blizzard)
    - [Addon policy checks](#addon-policy-checks)
  - [5. Curseforge](#5-curseforge)
    - [Project metadata](#project-metadata)
  - [6. Post-Packaging Verification](#6-post-packaging-verification)
    - [Generated ZIP tests](#generated-zip-tests)
    - [Publication follow-up (after final record update)](#publication-follow-up-after-final-record-update)
    - [Curseforge submission and moderation](#curseforge-submission-and-moderation)
- [Requirement Sources](#requirement-sources)
- [Requirements Satisfied by Design](#requirements-satisfied-by-design)
  - [Terms and EULA standing commitments](#terms-and-eula-standing-commitments)
  - [Blizzard standing commitments](#blizzard-standing-commitments)

## Completion Date
- Fill in after the required pre-packaging and ZIP tests pass. Later publication steps do not delay this date.
- Date: PENDING

## Intent
Ensure the add-on meets all criteria prior to public release.
- Target: World of Warcraft Retail 12.1.7
- Categories
    - Version and Requirements Review
    - Licensing
    - Project Specific
    - Blizzard
    - Curseforge
    - Post-Packaging Verification

## Checks and Results
- Complete all checks and tests before Final Pre-Packaging Checks.
- Briefly record how each test was performed and passed in Notes.
- After ZIP tests pass, update only the as-run text inside the ZIP, then verify the final archive.

Use earlier reviews and test results when they still meet the pass criteria for this release. Review or test only what is affected by changes to code, libraries, tools, the WoW client, requirements, or how files are used or distributed. Missing results, a known problem, or uncertainty about an earlier review also need a new check. Reference reused results in Notes. Version and requirements reviews still follow the timing stated below; final-file, ZIP, and publication checks need results for the exact files or events being checked.

### 1. Version and Requirements Review
These checks come first because version or rule changes may affect every later test. Use the existing update procedures. Resolve any changes before continuing.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☑ | 1.1 | WoW version and matching API references | Record the WoW client type/build and the versions of its API source and LuaLS definition files. Follow the API update procedure and finish needed updates before later tests. | 2026-12-12 — Refreshed Retail 12.1.7.71423 source `ff5f9e75` and matched TOC interface 120107. Full LuaLS passed with Ketho `d0b5b51f`, BlizzardInterfaceResources `e0ce0084` and FrameXML `05bdf455`. In-game checks remain pending. |
| ☐ | 1.2 | Bundled libraries versions | For each library, record the review date, official release link, latest stable version supported by our target WoW client, and version we will ship. Explain any choice to keep an older version. Check how library changes affect the addon code that uses it. |  |
| ☐ | 1.3 | Development-tool and reference versions | Use the existing maintenance rules to decide which tools or reference files need checking. Record their versions, whether they are still supported, and any update or reason to keep them. Finish updates that affect later tests before continuing. |  |
| ☐ | 1.4 | Requirements-checking tool results | The tool tests pass: downloading pages does not approve them, failures are reported, status checks do not change files, the correct page text is read, and review records use LF line endings. These tests check the tool, not the requirements themselves. |  |
| ☐ | 1.5 | Packaging tools test results | Tests using small sample addons pass. They confirm that incomplete checklists are rejected, previous versions are handled correctly, and a failed build leaves the existing ZIP intact. The real release ZIP is checked in section 6. |  |
| ☐ | 1.6 | If release requirements have changed | At the start of release preparation, read the official sources and applicable agreements. Record their links, versions/revision dates, review date, and any checklist changes. Read full agreements, not search excerpts. Record the clauses that apply to the standing design findings. Obtain missing sources and answer open questions before continuing. |  |

### 2. Licensing
Check permission to distribute our code, assets, and bundled libraries here. Selecting the license on CurseForge is part of the CurseForge section.

#### Addon and asset licensing
These checks cover the addon license and permission to ship assets. Record each asset's permission once in the shared review, rather than adding another checklist for each file type. Library permissions are recorded separately in the library review record.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 2.1 | Addon license | Record the license and copyright holder. The holder can license the addon-owned code, and the license permits this release. All questions about those rights have been answered. |  |
| ☐ | 2.2 | fonts, images, sounds, other assets | Every non-library asset has a recorded owner or permission allowing our use and distribution. Required notices are included at the recorded locations. |  |

#### Library Baseline Review
Keep each library's license, source, required notices, dependencies, and loading order in the library review record. Section 1 covers version updates.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 2.3 | Library license and source reviews still apply | The library record covers every bundled library, its source/version, permission to distribute it, required notices, dependencies, loading order, and files reviewed. |  |

### 3. Project Specific

These are our development checks for the addon.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 3.1 | Lua syntax | The Lua 5.1 syntax checker finishes successfully for all selected addon Lua files and reports no syntax errors. |  |
| ☐ | 3.2 | Code section markers (Lua regions) | The region checker passes. Opening and closing region markers are paired correctly and their labels match. |  |
| ☐ | 3.3 | Shared-code initialization and dependencies | The automated checker finds no shared tables created again by the wrong file, hardcoded replacements for established defaults, or unnecessary existence checks around required addon functions and controls. Documented exceptions for optional features are allowed. |  |
| ☐ | 3.4 | Whitespace changes | Git reports no whitespace errors in the changes being reviewed. |  |
| ☐ | 3.5 | LF line endings | The checked project text files use LF line endings. The checker reports no Windows CRLF endings; newly written review records also use LF. |  |
| ☐ | 3.6 | Run headless Lua tests | All 28 current test suites pass. Record the actual number of suites if that count changes. |  |
| ☐ | 3.7 | LuaLS results | LuaLS checks the full project using the recorded WoW definition files and reports no problems. |  |


#### Release acceptance
We use these checks to review release files, privacy, compatibility, documentation, and recovery.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 3.8 | Release files for private or unexpected content | Release files contain no passwords, private keys, private settings or chat exports, personal machine paths, or unexpected executable files. Check file contents and image metadata for private information. None of that content may be present when this test passes. |  |
| ☐ | 3.9 | Public repository for private information | Check public files and relevant Git history for private information. Record what was checked and remove or otherwise prevent publication of any sensitive information found. A file excluded from the release ZIP may still be public in the repository. |  |
| ☐ | 3.10 | WoW versions listed as supported | The WoW versions and client types we list as supported match what we have checked during development. The TOC, player guide, and CurseForge version labels agree. Remove unsupported claims or clearly state which versions have not been tested. |  |
| ☐ | 3.11 | Document known limitations | The player guide accurately describes known limitations and accepted minor issues. Any bug that prevents release has been fixed. |  |
| ☐ | 3.12 | Installation instructions | Following the instructions puts one correctly named addon folder and its TOC in the right place. Players can install or update without development tools or a junction. |  |
| ☐ | 3.13 | Choose where users can report bugs or get support | The chosen support/issue page is accessible to users and linked in the player guide. |  |
| ☐ | 3.14 | Changelog version and entries | The newest release heading matches the version in the TOC. Its entries describe the changes actually included in this release. |  |
| ☐ | 3.15 | Review the source and changes being released | Record the full Git commit ID. Review every outgoing change, including staged changes, unstaged changes, and new files Git is not tracking yet. Explain any addon files that differ from the recorded commit. Review changed packaging rules. Every outgoing change is intended and reviewed; private or temporary files are excluded. |  |
| ☐ | 3.16 | Previous release can be restored | Keep an identified, readable copy of the previous release ZIP. Its addon folder/TOC names are correct, and the instructions explain how to restore it. |  |
| ☐ | 3.17 | Explain settings limits when restoring an older addon version | The instructions explain that installing an older addon does not automatically restore older settings. Describe any SavedVariables backup, migration, or restore steps needed for this release. |  |
| ☐ | 3.18 | Current-release download link in the guide | The planned link in ADDON_GUIDE.md names the intended release. Keep the existing public download working until the replacement is published. README links to the guide section. |  |
| ☐ | 3.19 | Previous-version download link in the guide | The link in ADDON_GUIDE.md opens the correct previous-version location. Retained versions are listed accurately, or the guide explains that none are available yet. |  |

#### Gameplay coverage
Fix and test bugs during development. This release check confirms that the development results cover the release changes.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 3.20 | Development testing covers the release changes | Compare changes with the last accepted release and reference the development results that cover them. Record any extra in-game tests, why they were needed, and what passed. Fix any bug that prevents release. Include the WoW build and date for in-game results used. |  |

#### Final Pre-Packaging Checks
Finish the other required checks first. Scan the final addon files, record approval to generate the ZIP, and set PRE-PACKAGING COMPLETE. If code or content changes afterward, repeat the affected checks and scan.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 3.21 | Scan the final addon files for malware | The scan completes with no detection. Record the date, scanner, signature version/date, and files scanned. A skipped or aborted scan does not pass. |  |
| ☐ | 3.22 | Approve generating the release ZIP | The other applicable pre-packaging checks, including the malware scan, have passed. Notes explain any approved exception. The maintainer approves generating the ZIP for this exact source and version. |  |

- After the required checks in sections 1–5 pass, set Record status to PRE-PACKAGING COMPLETE and generate the ZIP.
- After the ZIP tests pass, fill Completion Date, set COMPLETE, and replace only release_tests_asrun.md inside that ZIP. Check that the other entries are unchanged and verify the final archive.
- Record the final ZIP checksum and later publication results outside the ZIP. Explain approved exceptions beside their tests.

### 4. Blizzard

#### Addon policy checks
These checks address Blizzard's addon requirements [B1]. The steps used to verify them are our own.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 4.1 | Startup & file loading | Required files load when needed, without unnecessary or endless repeated loading. Development results cover the loading paths used by this release. [B1] |  |
| ☐ | 4.2 | Check performance results and known problems | Any known performance problem caused by avoidable addon work has been fixed. Development results cover the affected behavior. [B1] |  |
| ☐ | 4.3 | Check new or changed text and images | Compare files with the saved content review. Read new/changed text and open or render new/changed images with suitable tools. Address unsuitable content before accepting the changes. Update file hashes only after review. [B1] |  |

### 5. Curseforge

#### Project metadata
These checks cover the project information CurseForge asks for before upload [CF1] [CF2].

| Pass | Item | Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 5.1 | Prepare the CurseForge project title | The chosen public name is available and follows the current naming rules. [CF2] |  |
| ☐ | 5.2 | Use the guide Summary as the CurseForge summary | The Summary in ADDON_GUIDE.md clearly describes what the addon does in English and matches its features. Copy that text directly into CurseForge. [CF2] |  |
| ☐ | 5.3 | Use Modules (Feature Description) from the guide as the CurseForge description | That section of ADDON_GUIDE.md describes the actual features and limitations in English and follows the moderation rules. Copy its wording, adjusting formatting if needed. Leave out other guide sections, including Installation and its download links. [CF2] |  |
| ☐ | 5.4 | Select the CurseForge project license | The platform selection matches the addon license. Bundled third-party files keep their separate licenses and notices. [CF1] |  |
| ☐ | 5.5 | Select the CurseForge categories | Every selected category describes what the addon actually does. [CF1] |  |
| ☐ | 5.6 | Prepare the CurseForge project image | The image meets the current size, content, and format rules, including 400x400 pixels. Permission to use and distribute it is established. [CF2] |  |

### 6. Post-Packaging Verification

#### Generated ZIP tests
After sections 1–5 pass, generate the ZIP and check it below. Then finish the as-run Notes and Completion Date, replace only that file inside the ZIP, and verify the final archive. Publication comes afterward.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 6.1 | Generated release ZIP | The ZIP verifier passes: required files/folders and TOC references are present, the as-run and TOC versions match, packaging rules are met, and no forbidden or unsafe entry is found. Record the result from ZIP generation; repeat verification if the archive changes. |  |

#### Publication follow-up (after final record update)
Do these steps after the final ZIP is ready. Record their results outside the ZIP alongside its checksum. They do not delay Completion Date or change an already published ZIP.

| Pass | Item | Check / Test | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 6.2 | Record the final ZIP checksum outside the archive | After the final as-run update, record the ZIP filename, version, and SHA256 in the permanent publication record. Keep the ZIP checksum outside the ZIP. |  |
| ☐ | 6.3 | upload is authorized | The user has authorized uploading/publishing this release with the intended visibility. |  |
| ☐ | 6.4 | Release is publicly visible | Intended users can open the chosen public release page. Check access directly; approval alone is not proof of public visibility. |  |
| ☐ | 6.5 | Download the public release file | The public download link successfully returns the expected release ZIP. |  |
| ☐ | 6.6 | downloaded ZIP checksum comparison | The downloaded ZIP has the same SHA256 as the final verified ZIP. |  |
| ☐ | 6.7 | Installation from public download | A normal installation from the downloaded ZIP is detected and loads with the expected folder, TOC, and assets. |  |
| ☐ | 6.8 | CurseForge app detection | The app recognizes the addon/project in the intended WoW installation. |  |
| ☐ | 6.9 | WoW client type selected by the CurseForge app | The app offers this release for the correct WoW client type and does not associate it with an unsupported type. |  |
| ☐ | 6.10 | updating through the CurseForge app | The app updates the previous release to this one without unexpected settings loss or incorrect folder placement. |  |
| ☐ | 6.11 | Add the available CurseForge link to the guide | ADDON_GUIDE.md links to the actual accessible CurseForge project/download. README links to the guide. No placeholder or unavailable link is described as ready. |  |
| ☐ | 6.12 | Post-push GitHub download links | The guide links download the intended current/previous versions, and the README link opens the right guide section. The downloaded previous-version ZIP matches the retained original checksum. |  |
| ☐ | 6.13 | Review initial bug reports | Check reports sent through the published support route. Reproducible bugs that prevent use of the release have a tracked fix or rollback response. |  |

#### Curseforge submission and moderation
Follow CurseForge's submission and review steps [CF1] [CF2], using the WoW client/version labels described in [CF3]. Complete only the steps that apply to this release.

| Pass | Item | Action | Pass criteria | Notes |
| --- | --- | --- | --- | --- |
| ☐ | 6.14 | Create or update the CurseForge project | The WoW project has the accepted title, description, license, categories, and image. Record its assigned project ID and link in Notes. [CF1] |  |
| ☐ | 6.15 | Select the verified ZIP for upload | Select the final verified ZIP. Its checksum matches the one recorded after the last as-run update. |  |
| ☐ | 6.16 | Choose Release, Beta, or Alpha | The choice matches the intended audience. The documented requirement for at least one Release file is met when default CurseForge app distribution is intended. [CF1] |  |
| ☐ | 6.17 | Select supported WoW version labels | The selected labels match the versions we have checked and do not imply support for untested clients. [CF3] |  |
| ☐ | 6.18 | Select the correct WoW client type | The selection matches the ZIP and TOC and the client type we have checked. [CF3] |  |
| ☐ | 6.19 | Provide the release changelog | The uploaded changelog describes this version and agrees with the changelog inside the ZIP. |  |
| ☐ | 6.20 | Declare required, optional, and incompatible addons | The platform settings match the addon's dependencies. Libraries already inside the ZIP are not listed as separate required downloads. [CF1] |  |
| ☐ | 6.21 | Choose when to publish | Record whether publication is immediate or scheduled before uploading. [CF1] |  |
| ☐ | 6.22 | Submit the release file | Submission succeeds. Record the assigned file ID, link, release version, and current status alongside the final ZIP checksum. Claim approval only when CurseForge reports it. |  |
| ☐ | 6.23 | Address CurseForge review feedback | Complete the requested corrections. Recheck any changed release files and verify the ZIP again. No requested correction is left unanswered. [CF2] |  |
| ☐ | 6.24 | Confirm CurseForge approval | CurseForge reports approval for the file ID belonging to this release. Check public visibility separately. |  |

## Requirement Sources
This working as-run owns the check definitions while we finalize the blank checklist. Once its structure and criteria are finalized, create the reusable template from it using the release procedure. The links below identify the official requirements. Section 1 checks whether they changed. Our own development checks are identified separately.

- Blizzard
    - [B1] addon policy
    - [B2] EULA; section 1 identifies the region/version that applies

- Curseforge
    - [CF1] project/file submission
    - [CF2] moderation
    - [CF3] CurseForge WoW TOC/flavor guidance

## Requirements Satisfied by Design
The design already satisfies these requirements. The Review trigger column identifies changes that require another review.

LsTweeks baseline: November 5, 2026; free distribution, readable source and direct-copy packaging, with no runtime advertising or donation mechanism.

### Terms and EULA standing commitments
Technical review: November 8, 2026. Checked the runtime inventory and searched all 86 addon Lua files, including the four bundled libraries, for gameplay/input, code-loading, network, and hook mechanisms. Inspected the matching call paths, the TOC, packaging policy, and player guide. Key paths are aura_frames/af_functions.lua and af_main.lua (right-click cancellation), af_managed_presets.lua (native cancellation), af_managed.lua and af_learned_buffs.lua (access/combat guards), and chat_copy_sghetti/ccs_logic_export.lua (local copying); module paths are relative to modules/.

The technical findings below are established; the full agreement review in item 1.6 remains pending. The official EULA page returned HTTP 403 again on November 8, 2026, after the November 5 failure. Search excerpts do not establish the applicable agreement text/version. Complete 1.6 before release. Section 2 owns code and asset distribution rights.

| Item | Requirement | How the design satisfies it | Review trigger |
| --- | --- | --- | --- |
| 4.4 | No unauthorized gameplay or input automation | The addon changes UI and sound settings; it does not control movement, select targets, cast spells, or run action macros. Buff cancellation requires a player right-click: custom frames reject it in combat, and managed static buffs use Blizzard's native cancellation control. [B2] | We add automatic gameplay actions, generated input, action macros, secure action buttons, or change buff-cancellation controls. |
| 4.5 | No deliberate exploits or cheats | The reviewed features use WoW addon APIs for display and settings. Aura code uses native managed controls and checks combat, access, and secret values. No deliberate exploit or restriction-bypass mechanism was found in the reviewed paths. [B2] | We change how restricted game data or actions are handled, remove their guards, or discover that a feature relies on a game bug. |
| 4.6 | No client modification or restriction bypassing | The runtime is TOC-loaded Lua and media. It ships no executable, DLL, client patcher, memory injector, or external process. Existing hooksecurefunc and HookScript callbacks run inside WoW and update UI behavior. [B2] | We add an external program, native binary, patching/injection mechanism, or a way around protected WoW restrictions. |
| 4.7 | No unauthorized connections to game services | The addon and bundled libraries have no network client, server emulation, protocol connection, or external bridge. ChatCopy reads and copies selected chat locally; it does not transmit it. [B2] | We add network access, an external service bridge, server/protocol emulation, or a dependency with those capabilities. |

### Blizzard standing commitments
These requirements come from Blizzard's addon policy [B1].

| Item | Requirement | How the design satisfies it | Review trigger |
| --- | --- | --- | --- |
| 4.8 | Free addon access. | All downloads and features are free; there are no paid or premium features. | We add charges, paid/premium features, access restrictions, or change how the addon is distributed. |
| 4.9 | Readable addon source. | The ZIP contains readable Lua/XML source files. | We change how source files are packaged, compile/minify/obfuscate them, or add a library that affects readability. |
| 4.10 | No in-game advertising. | The addon does not display advertisements or promotional content. | We add advertising, sponsorship messages, or promotional UI/content. |
| 4.11 | No in-game donation requests. | The addon does not ask for donations inside the game. | We add donation prompts or fundraising links inside the addon. |
| 4.12 | No excessive outbound chat/addon messages. | The addon sends no chat or addon messages. ChatCopy reads/copies chat locally; local notices are not sent to other players. | We add chat sending, addon-to-addon messages, or a library that sends messages. |
| 4.13 | Audio-content suitability. | The owner confirmed on November 5, 2026 that the bundled sounds are WoW sounds with volume changes only. | We add non-WoW audio, change speech/music content, or change the sounds beyond volume adjustments. |

[CF1]: https://support.curseforge.com/support/solutions/articles/9000197241-creating-and-submitting-a-project
[CF2]: https://support.curseforge.com/support/solutions/articles/9000197279-moderation-policies
[CF3]: https://support.curseforge.com/support/solutions/articles/9000209856-multi-toc-for-world-of-warcraft-addons
[B1]: https://eu.forums.blizzard.com/en/wow/t/wow-user-interface-add-on-development-policy/1642
[B2]: https://www.blizzard.com/en-us/legal/08b946df-660a-40e4-a072-1fbde65173b1/blizzard-end-user-license-agreement
