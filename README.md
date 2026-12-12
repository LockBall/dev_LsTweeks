# dev_LsTweeks
Development workspace for the L's Tweeks World of Warcraft addon.

## Table of Contents
- [Downloads](#downloads)
- [Layout](#layout)
- [Development](#development)


## Downloads
See the addon guide for [downloads and installation instructions](LsTweeks/ADDON_GUIDE.md#installation).


## Layout
- `LsTweeks/`: installable addon and public documentation. See the [full addon guide](LsTweeks/ADDON_GUIDE.md), [changelog](LsTweeks/CHANGELOG.md), [license](LsTweeks/LICENSE), and [credits](LsTweeks/sources.md).
- `internal_dev/`: project memory, planning, tools, tests, and packaging scripts. Its ignored scratch/ folder owns disposable per-run work; tests remove their own fixtures.
- `releases/`: current addon zip plus previous_versions/ for rollback zips; share the selected verified zip.


## Development
Run development commands from this repository root. Start with `internal_dev/agent-start.ps1`; command reference: `internal_dev/working_docs/proj_mem/code_map.md`.

For live work, the game's `Interface/AddOns/LsTweeks` directory links to this repository's inner `LsTweeks/` folder using a Windows junction. Edit the files here, then reload the game UI. Keep developer files outside the addon folder. Initial installation changes may require restarting the game.

The [working release checklist](LsTweeks/release_tests_asrun.md) is being finalized before generating its reusable template; see the [checklist lifecycle](internal_dev/tests_tools/packaging/public_release.md#as-run-record-lifecycle).

Public-release preparation and CurseForge submission are tracked in the [public release requirements and procedure](internal_dev/tests_tools/packaging/public_release.md).

Build releases with `internal_dev/tests_tools/packaging/package.ps1`. The package contains one `LsTweeks/` folder sourced from the inner addon directory. Migration progress is tracked in `internal_dev/working_docs/ToDo/dev_mode_go.md`.

The retained 00.24.00 download predates the completed-as-run requirement. Its replacement will be packaged only after the working as-run passes all required checks.
