# Packaging
Tools in this folder build the public CurseForge/manual release zip.


## Table of Contents
- [Files](#files)
- [Release Routine](#release-routine)
- [Build](#build)
- [Final Record Update](#final-record-update)
- [Package Rules](#package-rules)
- [Verify](#verify)
- [Content Review Comparison](#content-review-comparison)


## Files
- `LsTweeks/release_tests_asrun.md` (from the repository root): working checklist and release record. Template creation follows the lifecycle in public_release.md.
- `library_review_baseline.json`: accepted exact library/notice hashes, licensing/provenance decisions, and latest-stable review data.
- `package.ps1`: builds the release zip.
- `package-policy.json`: single source of truth for package include/exclude behavior.
- `verify-package.ps1`: verifies a generated release zip against `package-policy.json`.
- `test_packaging.ps1`: isolated fixture checks for exclusions, release/private boundaries, preservation of other versions and failed-candidate recovery, and failure propagation. Run with `pwsh.exe -NoProfile -File internal_dev/tests_tools/packaging/test_packaging.ps1`; its deliberate failure case prints an expected verification exception before the final pass message.


## Release Routine
The retained 00.24.00 ZIP predates the completed as-run requirement. For its first replacement, complete the working checklist through the pre-packaging checks and preserve the old ZIP unchanged. See the [checklist lifecycle](public_release.md#as-run-record-lifecycle).

The checklist starts with Version and Requirements Review (1), followed by Licensing (2), Project Specific (3), Blizzard (4), Curseforge (5), and Post-Packaging Verification (6). Tests use decimal subnumbers such as 1.1, 2.1, and 3.1. Complete categories 1–5 before generating the ZIP; then perform Generated ZIP tests and make the final record-only update before distribution.


For first public distribution and CurseForge submission, use [public_release.md](public_release.md) alongside this routine; it permanently owns requirements, first-launch acceptance, platform steps, and publication follow-up. Complete the requirement tables in LsTweeks/release_tests_asrun.md for each release; its permanent as-run copy ships inside that release zip. Preserve old records inside unchanged archived zips.

Start or continue a release with these simple file steps:
1. If LsTweeks/release_tests_asrun.md already belongs to the version being tested, continue it; preserve its results.
2. Follow [As-Run Record Lifecycle](public_release.md#as-run-record-lifecycle) for the current drafting stage, later template generation, and future resets. Before starting another release, confirm the prior zip contains its completed as-run. Preserve established findings under Requirements Satisfied by Design, with their original review date, scope, and triggers. Item 1.6 still requires the initial full agreement/source review. Carry forward the accepted Library Baseline Review too when its inputs match; review upstream version freshness separately. A new project establishes both baselines itself.
3. Fill the release version to match the TOC and start date; keep Intent focused on purpose, target client, and category order. Record actual tested builds and review details with their relevant checks, and finalize the source commit when settling the candidate. Do not add a template hash or repeat development fingerprints in Intent. The permanent procedure stays in development; do not carry previous per-release passes into the new copy.
4. Complete the requirement tables in the working as-run, using each row's pass criteria, and record actual outcomes. Use ☑ as the sole pass indicator and leave unresolved rows ☐. Record concise execution evidence in each checked row's Notes cell; reference shared scenario evidence rather than duplicating it. Packaging includes the as-run; the template, once generated, stays in development. Reset for the next version only after preserving the completed record inside its zip; there is no reset helper.

Use this sequence for an addon release. Internal tooling or documentation maintenance alone does not require an addon version bump or public changelog entry. Commands are owned by `code_map.md` `## Fast Commands`; the build and verifier commands below own packaging details.

1. Complete Version and Requirements Review first. Establish the target client/API-reference versions using the existing API-maintenance procedure; review bundled-library versions, relevant tool/reference versions when due, and applicable requirement revisions through their owning procedures. Reuse valid recent reviews and record version selections or explicit pins. Resolve resulting changes before downstream validation.
2. Apply any required compatibility migrations and reviewed updates. Preserve the prior accepted source/artifact, assess affected consumers, and record which development evidence remains valid or must be renewed. Use public_release.md Shared Release Review Evidence for changed packaging rules, asset permissions, and outgoing changes; do not add a duplicate version-review procedure here.
3. For a release containing public behavior or declared compatibility changes, choose the next addon version using the existing TOC format and add a matching newest-first changelog entry. Record concrete user-facing changes; distinguish source review from in-game verification. Add TOC interface declarations only when supported by the compatibility review, not to silence a preparation guard.
4. Validate the final candidate: run impact-selected headless tests and fast checks, plus LuaLS against the appropriate refreshed annotations when Lua/API compatibility is affected. A broad client compatibility review warrants all headless suites and full LuaLS. Record passes, failures, and deliberate skips against the candidate; rerun affected checks if subsequent edits invalidate them. Static/headless passes do not prove combat, taint, rendering, or event-order behavior.
5. Review change impact and reuse applicable development validation, following public_release.md Development evidence and release scope. Additional in-game testing is needed only where a change or concrete finding invalidates prior evidence or evidence is missing. Record the scope/decision in Notes; resolve functional bugs during development rather than adding recurring unchanged-feature release tests.
6. Complete Final Pre-Packaging Checks after development, reviews, baseline acceptance, and gameplay testing: screen the settled intended addon payload, record the scan result, and obtain the recorded final packaging decision. Then set Record status to PRE-PACKAGING COMPLETE. Further development or content edits require affected checks and screening again.
7. Build the release zip and require its automatic verifier to pass. Confirm its filename/version, public changelog, and intended contents. Initial packaging requires completed pre-packaging tests with execution Notes and Record status PRE-PACKAGING COMPLETE (or COMPLETE for an already completed run); the builder enforces this. Final verification failure preserves the previous distributable. Rebuild after changes to packaged files so the final artifact matches the tested candidate.
8. Verify the generated ZIP. Add a real-client installation/load check only when changed installation/loading behavior lacks valid development evidence. Complete the working as-run Notes and Completion Date, set COMPLETE, and replace only that entry in the tested ZIP following Final Record Update below.
9. Before publication, confirm the final candidate has passing required checks and recorded in-game acceptance, review the final diff/status, and identify the exact artifact and version being released. Commit, push, tag, or upload only within the user's authorized scope. Report remaining limitations and the actual publication outcome separately from package creation.


## Build
Run from the repository root:

```powershell
pwsh.exe -NoProfile -ExecutionPolicy Bypass -File internal_dev/tests_tools/packaging/package.ps1
```

Output:

```text
releases/<toc-name>-<version>.zip
```

The releases/ directory contains Git-tracked public release zips: the current finished zip and previous_versions/ for earlier packages. Commit the verified current zip, any previous-version moves, and the download link in LsTweeks/ADDON_GUIDE.md together. Remove the empty-history wording in the addon guide once a previous version exists. Per-run package staging lives under ignored internal_dev/scratch/package-<run-id>/ and is removed on success or failure unless KeepStage is explicitly requested. The builder verifies a staged candidate before replacing that version's zip. Failed verification preserves the previous usable zip. After a verified new version is published, other addon-version zips move into previous_versions/ unchanged; conflicting archive filenames fail preflight. Same-version rebuilds replace that version without retaining another copy. Build logs are not retained automatically.

Retain only artifacts with a current purpose. During a risky migration, one known-good rollback and conclusions recorded in the existing review notes are normally enough. Keep a standalone hash manifest only while an active comparison requires it. Successful scratch logs, duplicate Git snapshots, and repaired-environment backups can be removed after verifying recovery/evidence needs are covered. Keep failing-case diagnostics only while needed to resolve the issue. Keep any genuinely needed private recovery material in a deliberately chosen ignored location, with a reason and retirement condition. No permanent artifact directory is required. Disposable regression fixtures use unique per-run directories under ignored internal_dev/scratch/ and remove them on completion.

Keep one zip per previous version for rollback; repeated builds of the same current version do not create additional archives. Prune older versions deliberately when no longer needed; there is no automatic retention limit or cleanup service. No build publishes an artifact; select the individually verified zip for sharing.

The optional OutputDir must remain under releases. Output paths and staging refuse filesystem links; unexpected non-package output files/directories other than previous_versions/ fail preflight. KeepStage retains the scratch staging tree for deliberate inspection and prints its location; remove that retained run when finished.

The addon package name comes from the addon-root `.toc` filename. The version comes from `## Version:` in that `.toc` file.

`package.ps1` automatically runs `verify-package.ps1` after building.
Verifier failure produces a nonzero builder exit; fast validation also fails when its package step fails.


## Final Record Update
After local post-packaging tests pass, update the working addon copy of release_tests_asrun.md with its results, Completion Date, and COMPLETE status. Using an archive editor, replace only <addon>/release_tests_asrun.md inside the tested ZIP; this is the permitted final text update, not a rebuild of addon files.

Before/after comparison must show identical entry paths and identical decompressed bytes for every other entry. Verify the embedded as-run exactly matches the completed working record, rerun the package verifier, and record the finalized ZIP checksum externally. The existing package verifier checks structure/policy/version; it does not replace the unchanged-entry byte comparison. Perform comparison work in ignored repository-owned scratch and retain only conclusions. Do not distribute the ZIP until this final verification succeeds. Published ZIPs remain unchanged afterward.

## Package Rules
The zip must contain one top-level folder matching the addon-root `.toc` filename.

Included and excluded paths are defined in `package-policy.json` relative to the inner `LsTweeks/` directory. Repository development files are outside the source boundary.
Top-level files or folders ignored by `.gitignore` are treated as excluded by the verifier, so local cache/build artifacts do not need duplicate entries in `package-policy.json`.

Currently included public roots:

- `core/`
- `functions/`
- `libs/`
- `media/`
- `modules/`

Currently included public files:

- `LICENSE`
- `ADDON_GUIDE.md`
- `CHANGELOG.md`
- `release_tests_asrun.md`: version-matched public as-run procedure and actual acceptance results
- `sources.md`
- `<toc>` placeholder, resolved to the addon-root `.toc` filename

Currently excluded workspace/private paths:

- `.git/`
- `.agents/`
- `.claude/`
- `.github/`
- `internal_dev/`
- `releases/`
- `.gitignore`

Common ignored dev-only paths are excluded through `.gitignore`, including local virtual environments, editor caches, LuaLS check output, disposable package staging, OS junk, and temporary/compiler output.

README image assets under `media/readme_images/` and `media/svg/` are public-facing and included. Audio Volumes reference/log files under `modules/audio_volumes/sounds/` are public-facing and included.


## Verify
Run verification directly with:

```powershell
pwsh.exe -NoProfile -ExecutionPolicy Bypass -File internal_dev/tests_tools/packaging/verify-package.ps1 releases/<toc-name>-<version>.zip
```

The verifier checks:

- the zip opens successfully
- the zip has one top-level folder matching the addon-root `.toc` filename
- required included roots/files from `package-policy.json` are present
- excluded roots/files from `package-policy.json` are absent
- every top-level addon file/folder is accounted for by an include rule, an explicit exclude rule, or `.gitignore`
- the zip file count matches the number of policy-included workspace files
- invariant required public files/roots are present even if the policy is edited incorrectly
- invariant forbidden private/workspace roots are absent even if the policy is edited incorrectly
- all Lua/XML files referenced by the addon-root `.toc` file exist inside the zip
- entries do not use unsafe rooted or parent-traversal paths

After building, inspect `releases/<toc-name>-<version>.zip` externally if desired.

## Content Review Comparison
Run from the development root before item 4.3 is completed. This reads the baseline and lists content additions, byte changes, and removals; it never approves or rewrites review evidence. public_release.md owns the review rules. Any unsupported format still needs review.

```powershell
$payloadRoot = (Resolve-Path LsTweeks).Path
$baseline = Get-Content internal_dev/tests_tools/packaging/content_review_baseline.json -Raw | ConvertFrom-Json
$previous = @{}
foreach ($entry in $baseline.files.PSObject.Properties) { $previous[$entry.Name] = $entry.Value.sha256 }
$current = @{}
foreach ($file in Get-ChildItem -LiteralPath $payloadRoot -File -Recurse) {
    if ($baseline.excludedExtensions -contains $file.Extension.ToLowerInvariant()) { continue }
    $relative = [IO.Path]::GetRelativePath($payloadRoot, $file.FullName).Replace('\', '/')
    $current[$relative] = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
}
$changes = @(
    foreach ($path in $current.Keys) {
        if (-not $previous.ContainsKey($path)) { "ADDED: $path" }
        elseif ($current[$path] -ne $previous[$path]) { "CHANGED: $path" }
    }
    foreach ($path in $previous.Keys) {
        if (-not $current.ContainsKey($path)) { "REMOVED: $path" }
    }
)
if ($changes.Count) { $changes | Sort-Object } else { 'Content matches the reviewed baseline.' }
```

For image inspection, use the project venv's documented Pillow and resvg_py tools. Inspect original files; decoding outputs are scratch previews, not replacements for reviewed assets. Hash original files after accepting the review and record any tool/scope change. Do not regenerate all baseline hashes blindly after editing content.
