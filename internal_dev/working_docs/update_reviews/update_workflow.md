# Retail update workflow
Use the [Retail compatibility tracker](../retail_compatibility.md) across all builds. Git retains earlier versions. Keep release approval in the [release checklist](../../../LsTweeks/release_tests_asrun.md).


## Table of Contents
- [1. Run the assessment](#1-run-the-assessment)
- [2. Decide what changes](#2-decide-what-changes)
  - [Accepting a reference](#accepting-a-reference)
- [3. Verify and release](#3-verify-and-release)
- [4. Maintain the tools](#4-maintain-the-tools)


## 1. Run the assessment
From the repository root with PowerShell 7, Python 3.10+, Git and the [existing WoW toolchain](../../tests_tools/tools_notes.md), run the assessment once per update.

```powershell
pwsh.exe -NoProfile -File internal_dev/check_wow_update.ps1
```

- **a** This refreshes Retail live and annotations, allowing a newer interface for review. It also reads the four configured WowAce file indexes with curl, refreshes official policy text without acknowledging changes, checks the local foundation checkout, runs all Lua suites and runs full LuaLS. It leaves the TOC, addon files, library selection, foundation checkpoint and release record alone.
- **b** Add `-Offline` for a cached replay, including after a successful session refresh. This still runs validations, updates the same status block and replaces the temporary comparison. It cannot establish current upstream versions. Use `-Base <source-commit>` to override the comparison start. The default uses the reviewed commit in [reviewed_sources.json](reviewed_sources.json), falling back to the previous one when replaying that reviewed target.
- **c** Read the console for check results. The updater replaces only the text between the two `retail-status` comments in the tracker. Keep all decisions, evidence and test notes outside those markers. Each run replaces `internal_dev/scratch/retail_changes.json`. If comparison fails, the file records an error and the tracker retains its last valid assessment.
- **d** Nonzero exit requires attention, including an undeclared interface or a version mismatch. Foundation findings are advisory. A successful run still needs human review. If refresh fails, inspect its error before retrying. Check the managed junction target and WSL path conversion before regeneration. Preserve unexpected paths for inspection.
- **e** The first fetch completes the existing shallow history for the selected Blizzard branch. A fresh live checkout starts at the tracked project checkpoint. Newer source or changed annotation inputs use a detached Git worktree under `internal_dev/tests_tools/.wow-api-source/candidate-live/live` with separate annotations. The assessment runs LuaLS against that candidate. A new fetch may replace a pending candidate while the active branch stays put. On a fresh machine there may be no previous local annotations to preserve.
- **f** For a pending candidate use `-Candidate` with `api_lookup.ps1` or `run_luals_ketho.ps1`. Their default and the editor use the active cache. The comparison records both revisions in the temporary JSON. Confirm matching source and annotation receipts after any interrupted refresh.


## 2. Decide what changes
- **a** Inspect changed declarations and their consumers. In JSON, `api` records additions, removals, modifications and member-name changes. Look in `candidates` for token or qualified-name matches and `indirect` for ambiguous method names. Inspect changed files in `documents` even when no declaration matched. Compare the two commits directly for changed arguments, security flags, structures and annotations.
- **b** Inspect `ui` for changed Lua, XML and TOC paths and matching symbols. Prioritize the watched modules in the summary. Matching is lexical. Dynamic lookups, aliases, indirectly consumed fields and changes in generated formatting can escape detection. Matches in unrelated objects or strings can be false positives.
- **c** Classify each material finding as Retail, Forever, shared or unknown. Confirm path hints against TOC game types and actual callers. Separate confirmed behavior from inferred motivation. Update the existing finding or assign the next unused R number. Record the first affected build, evidence, next action and any trigger for reopening. Preserve the ID as the issue moves. No new entry is needed for a build with no new findings. Keep [Forever work](../ToDo/wow_forever_support.md) deferred until applicable.
- **d** Review bundled hashes and the first stable listing separately from target-client support. A changed listing requires review before adoption. Follow the [release procedure](../../tests_tools/packaging/public_release.md) for library and policy decisions and the [foundation workflow](../proj_mem/project.md#workflow) for scoped adoption.


### Accepting a reference
Leave a candidate pending while testing. When its source and annotations have been reviewed, validation has passed, the TOC declares the interface and the user approves, set `$reviewedCommit` to the full 40-character candidate hash printed in the assessment. Review any later hotfix before using its hash.

```powershell
.\internal_dev\check_wow_update.ps1 -Accept $reviewedCommit
```

Acceptance requires the latest comparison to be a successful candidate assessment. It rechecks the staged files, Blizzard commit, annotation inputs and generator wrapper against that assessment before activating anything. If the comparison is missing, rerun the assessment and review the results. A change to the annotations alone also requires review.

Acceptance fast-forwards the active branch, rotates the comparison pins when the source changes and removes the temporary source worktree. Old annotation checkouts are reused for the next candidate. Run with `-Offline` to verify the active reference and refresh the tracker before committing it with the pins. Timestamps and run mode stay in the temporary comparison so identical results leave the tracker alone.

If interrupted during promotion, inspect `candidate-live/promoting`, the Git worktrees and the receipts before retrying. If the project checkpoint changed on another machine, preserve any pending work and reinitialize the managed cache from the new checkpoint. Reference acceptance leaves addon versions, in-game results and release approval unchanged.


## 3. Verify and release
- **a** Record exact builds, tests and required fixes. Obtain explicit authorization before runtime edits, support declarations or version changes. Recheck the TOC, latest versioned changelog heading and working release record after edits. Rerun affected validation.
- **b** Run the [in-game checks](../retail_compatibility.md#pending-in-game-verification). Keep failures open and record the tested build before moving verified fixes to Resolved. Keep untested scenarios pending.
- **c** Follow the [release routine](../../tests_tools/packaging/package_me.md#release-routine) separately. The assessment never packages, publishes or marks release tests complete.


## 4. Maintain the tools
- **a** Maintain `wow_reference_sync.ps1`, `wow_reference_git.ps1`, `wow_api_diff.py` and their shared Git tests in `dev_foundation`. Adopt reviewed copies in this workspace and compare their hashes. Keep the local `sync_wow_api_reference.ps1` entry point when adopting updates. It supplies the LsTweeks TOC, cache, annotation generator and live checkpoint paths. The assessment runs without a foundation checkout.
- **b** Run the tool regression suite with the repository Python interpreter. Local Git fixtures cover initial setup, hotfixes, dirty worktrees, stale approval, rollback and promotion.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s internal_dev/tests_tools/tooling_tests
```
