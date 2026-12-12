# LsTweeks Public Release Requirements and Procedure
Official sources reviewed November 5, 2026. This permanent guide owns public-release requirements, first-launch preparation, recurring acceptance, and CurseForge submission. Preserve and maintain it across releases.

## Table of Contents
- [Requirements Change Checks](#requirements-change-checks)
- [Process and Evidence](#process-and-evidence)
- [As-Run Record Lifecycle](#as-run-record-lifecycle)
- [1. First Public Release](#1-first-public-release)
- [2. Candidate Acceptance](#2-candidate-acceptance)
- [3. CurseForge Submission](#3-curseforge-submission)
- [4. Published Download](#4-published-download)
- [Future Updates](#future-updates)
- [Version and Requirements Review](#version-and-requirements-review)
- [Library Baselines and Upgrade Review](#library-baselines-and-upgrade-review)
- [Text and Image Review Baseline](#text-and-image-review-baseline)
- [Shared Release Review Evidence](#shared-release-review-evidence)
- [Final Pre-Packaging Order](#final-pre-packaging-order)


## Process and Evidence
Packaging commands and candidate preparation are owned by [package_me.md](package_me.md). Keep this procedure intact. For each release, complete the permanent as-run copy at LsTweeks/release_tests_asrun.md; packaging includes it inside LsTweeks/ in the zip. ToDo may hold disposable investigations, not the authoritative release evidence. The working as-run currently owns every item designator, action, and pass criterion. Its drafting and future template creation are described in As-Run Record Lifecycle below. Never carry a prior release pass forward as acceptance for another candidate.

The reusable official-process summary is in dev_foundation/environments/wow/wow_public_release.md; this procedure remains usable without that checkout through the source links below.
- [CurseForge submission steps](https://support.curseforge.com/support/solutions/articles/9000197241-creating-and-submitting-a-project): project fields, upload, release type, dependencies, publication timing, and review.
- [CurseForge moderation](https://support.curseforge.com/support/solutions/articles/9000197279-moderation-policies) and [page guidance](https://support.curseforge.com/support/solutions/articles/9000199552-project-submission-guide-and-tips): acceptable project material and functional description.
- [WoW TOC/flavor guidance](https://support.curseforge.com/support/solutions/articles/9000209856-multi-toc-for-world-of-warcraft-addons): folder identity, interfaces, and upload tags.
- [Blizzard addon policy](https://eu.forums.blizzard.com/en/wow/t/wow-user-interface-add-on-development-policy/1642): addon distribution and behavior requirements.

The platform steps below reflect those sources; our acceptance tests, privacy review, and rollback checks are additional engineering practice. Check official requirements in category 1. Reuse valid development results and requirement reviews; repeat only the work affected by changes or uncertainty.


## Version and Requirements Review
Preparation also confirms that the requirements-checking and packaging tools have valid test results. Reuse those results while the tools are unchanged; run their fixture tests when the tools change, before relying on them. Generated ZIP tests later check the actual release archive, not the packaging-tool fixtures.

Complete this first, before engineering, compliance, and packaging checks. Establish the target client/API inputs, review bundled-library versions, review relevant development-tool/reference versions when their existing maintenance procedure calls for it, and review applicable official requirement revisions. Use the owning API, library, tool-maintenance, and requirements-change procedures rather than a second update system. Reuse valid recent evidence. Resolve adopted changes and their compatibility implications before relying on downstream test results; reopen affected checks if those inputs change again. Current-version discovery does not itself authorize installation, publication, or a blind upgrade.

## As-Run Record Lifecycle
- While the checklist is being developed, LsTweeks/release_tests_asrun.md is the only working copy of its definitions. Keep release checkboxes unchecked and Notes blank during this drafting stage; preserve the standing design findings and user edits. Do not maintain a second template alongside it.
- Once the checklist structure and pass criteria are finalized, generate internal_dev/tests_tools/packaging/release_tests_template.md from that blank as-run. Finalized here means the checklist design is complete, not that its tests have passed. Preserve the agreed definitions and standing findings; use a generic title, PENDING release version/start/completion dates, IN PROGRESS status, unchecked release boxes, and blank Notes in the template. Keep the working as-run metadata intact. Afterward, the template becomes the master for future runs and stays in development.
- For later releases, preserve the preceding completed record inside its unchanged ZIP before copying/resetting the working as-run from the generated template. Continue an active run rather than replacing its results or user edits.
- Use five columns: Pass, Item, Test, Pass criteria, Notes. Check only criteria actually met; Notes concisely identify how the test was performed and passed. Failed, pending, or skipped tests remain unchecked. Keep private logs/settings and personal paths out of public evidence.
- IN PROGRESS means acceptance is unfinished. After all applicable category 1–5 tests, including final screening/approval, pass, set PRE-PACKAGING COMPLETE and generate the ZIP. The builder validates every pre-packaging group and execution note; category 6 is not a prerequisite for this initial build.
- Perform category 6 Generated ZIP checks against the actual archive. Game testing is needed only if changed installation/loading behavior lacks applicable development evidence; archive/layout verification does not require a new feature regression tour. Record the results in the working as-run. Once release acceptance tests pass, fill Completion Date and set COMPLETE. Publication actions are follow-up rather than prerequisites for that local test-completion date.
- Make the final tiny text-only update by replacing only the ZIP entry <addon>/release_tests_asrun.md with the completed working copy. Compare entry names and decompressed content hashes before/after: every other entry must be unchanged. Verify archive structure, TOC/version, final record contents, and source correspondence afterward. If another entry changed, the tested payload has changed and affected acceptance must be repeated.
- Only after this final record update is the ZIP sealed for distribution. Record its final checksum and final integrity-verification result externally. Do not embed the ZIP's own checksum. Upload/moderation/public-download/app observations occur afterward and are recorded externally against the final artifact.
- Preserve published/historical ZIPs and their embedded records. Do not reopen a distributed ZIP to add later hosting results; a correction needs a distinct artifact/version. No commit, push, tag, or upload is authorized by checklist completion alone.


## 1. First Public Release
Use the origin-grouped platform, Blizzard, license, and project requirements in the working as-run: licensing, asset permissions, privacy, addon policy, and project material. The checklist owns the checkboxes; this procedure owns the workflow. Keep individual permission evidence in the shared inventory review; library-specific evidence belongs in the existing library review record.

## 2. Candidate Acceptance
Public project text is owned by ADDON_GUIDE.md: use its Summary for the platform summary and its Modules (Feature Description) section, including module subsections, for the platform description. That description ends before Installation; do not copy the whole guide or maintain a second feature-description draft. Checklist items 5.2 and 5.3 own the acceptance criteria.

Use the project engineering and project release criteria in the working as-run. Record each install/settings/runtime scenario separately. Complete pre-packaging tests, set PRE-PACKAGING COMPLETE, and generate the ZIP. Perform Generated ZIP tests, finalize the as-run Notes/Completion Date, and replace only that entry inside the ZIP. Final archive integrity checks must pass before distribution.

## 3. CurseForge Submission
After packaging, use the CurseForge submission and moderation follow-up table. Record upload metadata, authorization, submission, moderation, and actual availability as distinct results outside the sealed zip.

## 4. Published Download
Use the project publication verification table for public download, hash, installation, app behavior, links, and initial monitoring. Preserve the completed as-run inside its original zip.

## Future Updates
Use package_me.md for each candidate; apply sections 2-4 and complete a new as-run copy for that version. Preserve prior copies inside their original zips. Revisit section 1 when dependencies, assets, license, policy, privacy exposure, or public claims change. Maintain this permanent procedure as requirements evolve. Keep version-specific evidence separate, without recurring log folders or duplicated command ownership.


## Requirements Change Checks
The Python 3.10+ standard-library checker monitors the five official sources above. It does not require an installed Python package and never installs Python. Run commands from the development repository root; use its existing Python environment where available.

```powershell
python internal_dev/tests_tools/packaging/check_release_policies.py --root .
python internal_dev/tests_tools/packaging/check_release_policies.py --root . --refresh
python internal_dev/tests_tools/packaging/check_release_policies.py --root . --accept-review <review-fingerprint>
```

The first command is offline and read-only. Refresh explicitly retrieves the article bodies and link destinations, excluding page navigation and scripts, and shows differences from the last reviewed text. It never acknowledges changes. The acknowledgement command requires the exact fingerprint printed by the successful refresh; use it only after inspecting the changes, deciding their applicability, and updating the permanent procedure when needed. An initial capture also requires review. Network/extraction failures remain unresolved; they cannot replace or acknowledge the reviewed baseline. Changed markup may require repairing the extractor rather than changing the release rules.

Startup reports cached status without network access. Review missing/failed/changed checks during release preparation; check the official sources during category 1 and repeat only if a relevant change is suspected or a long pause makes that review uncertain. Record why a repeat check was needed; uploading alone does not require another refresh. The last-check date is informational; there is no fixed calendar expiry. No scheduled task or background polling is created. No change detected means matching extracted text, not proven compliance or coverage of every linked legal document; review newly referenced requirements and changes outside these five pages manually.

Review and acknowledgement are distinct from fetch time. The tracked internal_dev/release_policy_review.json stores source URLs and reviewed SHA256 fingerprints/date. Ignored internal_dev/tests_tools/.release-policy-cache/ keeps only latest.json and reviewed.json, replacing them on refresh/review; no accumulated snapshots or raw HTML. If the cache is absent after cloning, refresh again: matching tracked fingerprints establish the same reviewed text, while unavailable local historical text limits the readable diff. Do not reset the tracked receipt just to silence a warning. A changed source set, unreviewed content, missing initial baseline, or failed fetch exits nonzero; ordinary startup treats this as advisory, while public release preparation must resolve it.

The checker is internal tooling and stays outside the addon zip. Keep its source list, extractor, tests, and procedure in sync when official pages move. Acknowledging a baseline is an agent/maintainer review action, not CurseForge approval or a publication action.

Policy-checker implementation regression tests live separately at internal_dev/tests_tools/tooling_tests/test_release_policies.py. They test the checker software. The preparation checklist confirms those results are still valid; rerun the tool tests when the checker changes. They do not replace review of official requirements.

Start with Version and Requirements Review, then Licensing, Project Specific, Blizzard, Curseforge, and Post-Packaging Verification. Complete the first category and resolve adopted version/requirement changes before downstream validation; complete all applicable categories 1–5 before generating the ZIP.

Use sections 1 Version and Requirements Review, 2 Licensing, 3 Project Specific, 4 Blizzard, 5 Curseforge, and 6 Post-Packaging Verification. Tests use decimal subnumbers, starting at 1 within each section and continuing across its nested groups. Keep source/template numbering synchronized; standing Blizzard commitments at the bottom continue section 4 numbering without duplicate IDs.

Place requirements satisfied by design at the bottom of the working as-run and include them when generating its template, outside routine release testing. Establish the project baseline once and revisit an entry only when the project explicitly changes the behavior it describes. Preserve origin, design basis, and the relevant behavior-change trigger. Performance, new content, asset rights, and other change-sensitive checks remain in the release tables.

## Text and Image Review Baseline
content_review_baseline.json owns the reviewed addon-relative file hashes, scope, method, tool versions, findings, and review date for item 4.3. The November 5 baseline covers 96 text files and 8 images. Scope is the addon folder, excluding .ogg and .ttf binaries: audio suitability has its standing native-audio basis; font licensing remains a separate check. Runtime chat/user-entered names, external Blizzard assets, and distribution rights are outside this content scan.

For each later release, compare the intended addon files against the reviewed hashes using package_me.md. Review only additions and changed hashes; for text inspect the diff and affected visible context, and for images decode/render the complete changed image (all frames if animated). Any new/unrecognized format requires classification and an adequate decoder, not automatic acceptance. Record removals and verify nothing still references the removed asset. A rename may reuse an identical reviewed hash when its presentation/context is unchanged.

Keep the prior reviewed hashes until the changes are accepted. Advance only reviewed entries and record the result/date; a clean hash comparison carries forward the earlier review without re-scanning unchanged files. Reassess relevant previously reviewed content when the official content policy, scope, external resources, or display context changes. Review the final as-run text before hashing it; do not embed this external manifest's hash back into that file.

Every decoder/renderer addition or upgrade is documented in tools_notes.md with version, source, scope, and verification. The baseline records the versions actually used. Unsupported/failed decoding leaves the item unresolved. Keep previews, catalogues, and installation scratch under ignored internal_dev/scratch and remove them after retaining conclusions; do not ship development decoders or baseline manifests in the addon.

Terms/EULA technical findings belong under Requirements Satisfied by Design in the working as-run, with their original review date, scope, and specific review triggers. Item 1.6 owns the initial full agreement/source review: identify the applicable text/version, relevant clauses, and any changes needed to these findings. A technical finding does not complete that source review or grant distribution rights; section 2 owns permissions. The five-page requirements checker does not fetch the full EULA. Finish any affected design review before approving packaging in Final Pre-Packaging Checks. Preserve established findings when resetting per-release tests. New projects establish their own findings; foundation starters contain no transferred approval.

## Library Baselines and Upgrade Review
Use this process for any number of bundled libraries. The release checklist has one upstream-status gate (1.2) and one carried-forward licensing/provenance gate (2.3), separated by requirement origin. library_review_baseline.json owns the individual library data and file inventory; do not expand the checklist when libraries are added.

1. Reconcile the actual bundled libraries, notices, dependencies, and TOC load order with the review record. Identify additions, removals, and changed entries; an unknown library or unexplained file leaves the review incomplete.
2. For each inventory entry, check its official upstream release source for the latest stable release supported by the target client. Record the source, check date, latest version, selected version, and adoption or explicit compatibility-pin decision in that entry. Evaluate alpha/beta/trunk separately; latest discovery does not authorize a blind update.
3. Inspect changed code, API contracts, permissions, and required notices. Carry unchanged accepted license/provenance evidence forward; reopen only affected entries. Record removals and resolve dependent consumers.
4. Preserve the prior source/artifact, apply reviewed updates from authoritative versioned sources, retain notices, and run affected consumer checks; broad/shared changes warrant full suites. Record compatibility conclusions and remaining real-client rendering, dragging, menu, protected-behavior and reload/persistence checks. Add the public changelog entry and settle the outgoing version before packaging; do not rewrite an old published release to claim the update was already tested.
5. Reconcile the final inventory again and update only accepted baseline entries. Pass 1.2 only when every library has its upstream decision; pass 2.3 only when the entire inventory has accepted licensing/provenance evidence. Any unresolved entry keeps its corresponding inventory-wide gate unchecked.

Packaging requires the completed inventory-wide library-baseline gate and compares the actual libs/ file set/hashes with the accepted baseline before touching output. This detects additions, removals, source edits and notice changes without re-auditing unchanged files. It performs no network/update action. After accepting an affected review, update only its relevant baseline data/hash entries. The normal update check and the one-time rights review are separate operations.

Current selection reviewed November 5, 2026: LibStub minor 2 (stable 1.0.2-70000 runtime), CallbackHandler stable 1.0.9/minor 8, LibDataBroker v1.1.4/minor 4, and LibDBIcon v12.1.2/minor 57. LibDBIcon was updated from minor 55; all 28 headless suites passed with an added real-library launcher test. Its in-game minimap checks remain pending. sources.md links the shipped libs/THIRD_PARTY_NOTICES.md; upstream library code is not relicensed as addon-owned code.

## Shared Release Review Evidence
Keep checklist rows for actual requirements, substantive review outcomes, and necessary release decisions. Put supporting details—such as agreement versions, test client/build, and assigned platform IDs—in the relevant result, not separate recordkeeping checkboxes. Use existing code/library/package records instead of creating another inventory. Reuse ZIP-verifier results for checks it already performs.


### Packaging rules and asset permissions
The packaging policy owns the include/exclude rules. The packaging tools generate the file list from those rules and the addon folder; do not maintain a second list by hand. Review changes to the rules as part of the outgoing-change review. Record the actual ZIP verifier result once in Generated ZIP tests, reusing the result from generation while the archive is unchanged. Library and asset permission records explain rights to distribute those files; they do not duplicate the package file list. Repository privacy remains a separate review.

Apply one rights-review process to any number of non-library assets: identify the source/owner and applicable grant, verify that it permits the actual bundled use/distribution, identify required notices and their shipped locations, and record the disposition. Keep the individual evidence once below the asset-rights table in the as-run; publish required credits/notices in the existing public documentation. A record may cover an explicit group of files only when the same evidence covers them all. Carry accepted unchanged entries forward with their original review date and scope; reopen additions, changed assets, permission changes, and distribution-scope changes. Unknown origin or permission remains unresolved. Content-suitability screening and native-audio design claims do not grant redistribution rights.

### Release source reconciliation
Once the candidate is settled, record the full source commit, the outgoing changes reviewed, and any differences between that commit and the addon files. Include changes to packaging rules in this review; use the previous review for unchanged rules. Resolve unrelated/private/temporary changes. Record this once in the source-review test, rather than reviewing the same diff under several headings. It does not authorize committing, pushing, or uploading. Later changes require repeating only affected checks.

### Development evidence and release scope
Functional defects are reproduced, tested, and resolved during development before a release candidate is accepted. Release preparation reviews actual changes and confirms applicable evidence; it does not impose a fresh manual tour of unchanged features.

Reuse prior acceptance for unchanged behavior. Select additional in-game validation only when changed code, dependency/client behavior, loading/packaging behavior, or a concrete finding could invalidate it, or applicable evidence is missing. Record the reason, affected behavior, and existing or newly obtained evidence in Notes. Test the affected scope during development; do not rerun it at release if the evidence still applies. Record a justified no-additional-gameplay decision when appropriate. First-time features/defaults and settings migrations need development validation; they are not recurring release scenarios once their evidence remains applicable. Reopen scope when later changes or findings warrant it.

For example, an upstream minimap-library change may justify targeted validation of the integration; a release that does not affect it does not repeat icon appearance, clicking, dragging, visibility, and tooltip checks. Headless tests remain available as regression coverage, with selection owned by the existing test guide.

## Final Pre-Packaging Order

The working as-run owns the final readiness checkboxes and pass criteria. Complete development, reviews, baselines, and gameplay testing; screen the settled payload and record final pre-packaging approval. Set PRE-PACKAGING COMPLETE, generate the ZIP, complete applicable Generated ZIP tests, finalize the working record, replace only its ZIP entry, and verify the final archive. Further development or content edits reopen affected checks and screening. The builder must require the Final Pre-Packaging Checks section and reject missing or unchecked final-readiness rows before touching release output.
