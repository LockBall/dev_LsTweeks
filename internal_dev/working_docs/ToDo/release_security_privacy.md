# Pre-Public Release Security and Privacy Review

## Table of Contents
- [Scope and Result](#scope-and-result)
- [Findings](#findings)
- [Asset Organization](#asset-organization)
- [Publication Decisions](#publication-decisions)
- [Evidence and Limits](#evidence-and-limits)
- [Superseded Preparation Candidate](#superseded-preparation-candidate)


## Scope and Result
Reviewed November 4, 2026: the 153-file LsTweeks payload, all 12 top-level release zips, local backup archive boundaries, public repository/release metadata, and relevant Lua behavior. This is preparation for broader distribution; only the owner and one friend have used the addon so far.

No obvious credentials, private keys, personal saved settings, unexpected executable files, or outbound telemetry/message-sending/dynamic-code-loading calls were identified in the current payload. The current release matches that screened payload byte for byte. This is a scoped screening result, not a guarantee against vulnerabilities.

Originally screened November 4 artifact: releases/LsTweeks-00.24.00.zip (superseded locally by the preparation candidate below)
SHA256: 9E83EDA1F0A88956F3DD3A64155F53EFBD7D1981F2B48D89ADDC1C5F12EFBB65


## Findings
- Distribution boundaries: the current addon zip excludes internal_dev, Git/editor state, local environments, and SavedVariables. No unsafe paths, duplicate entries, or archive symlinks were found in the inspected archives.
- Older 0.9.5/0.9.6 zips contained local audio-conversion paths, not detected credentials. These and the other obsolete historical package copies were deliberately deleted locally during retention cleanup; no hosted assets were removed.
- Two small PNG documentation graphics contain Adobe editing timestamps, software identifiers, and document IDs. No email, local path, creator identity, or GPS metadata was found. This is optional metadata minimization, not a detected personal-data breach.
- SVGs showed no detected scripts, event-handler attributes, or external image-fetch references. Font name tables and OGG comments showed no detected private local paths or credential indicators. The two PNGs were also visually inspected.
- ChatCopySghetti copies readable chat on user action, omits private-name escape payloads, and clears popup text on close. It does not persist chat text or send it elsewhere in the reviewed code. Manually copied chat can still contain player names or private conversation; users should review it before sharing.
- Repository snapshots and environment repair archives are private development data. Redundant copies were removed after confirming Git recovery and successful repair; none should be included in distribution output.
- At the November 4 review, GitHub source visibility was public, no hosted GitHub releases existed, and local zips were untracked. On November 5, the owner requested Git-tracked release zips with README download links; current and retained previous-version zips are now eligible for commit and will become public when pushed. The deleted historical zips are not being restored.


## Asset Organization
Completed: current package candidates are separate from private local data, and the live addon payload is unchanged. The initial move preserved all files; a subsequent deliberate retention cleanup discarded 11 obsolete packaged builds, Git-recoverable duplicate snapshots/patches, successful audit logs, and verified-repair backups.

The redundant local evidence folder was removed after checking its manifest against the recorded Git checkpoint, source, current release, and external rollback. Conclusions are retained in this note and the migration follow-up; content history remains in Git. The current release and known-good physical rollback beside the game installation remain. Disposable work stays under ignored internal_dev/scratch/ and is removed by its owning test. New-version builds retain prior public addon zips in releases/previous_versions/; development evidence and audit logs are not archived automatically. Keep extra material only for a concrete current purpose and retire it when that purpose ends.

Packaging still verifies candidates before replacement, rejects unsafe/linked output, propagates failure, and moves prior addon-version zips unchanged into releases/previous_versions/ after a verified new version is published locally. Updated regression checks passed. Same-version rebuilds do not retain extra copies; older archives are pruned deliberately.


## Publication Decisions
These are preparation choices, not evidence of a current credential leak:
- [x] All 11 obsolete historical release copies deliberately removed after review; only version 00.24.00 remains in releases.
- [x] Private data separated, then reduced to compact evidence. Duplicate snapshots/repair backups were removed; the external known-good rollback remains.
- [ ] Decide whether to strip nonessential image editing metadata before broader distribution.
- [ ] Consider a concise player-guide reminder to review manually exported chat before sharing.
- [ ] If source-repository privacy is part of the launch scope, review tracked development documents/logs and Git history separately; release-file exclusion does not make the public repository private.


## Evidence and Limits
Evidence conclusions and scope are retained in this note; Git checkpoint e17ac19 retains the baseline addon contents. Successful raw logs and detailed transient scan reports were removed after their conclusions and scope were recorded here.

Defender was enabled; its installed signature timestamp was November 3, 2026. Non-remediating custom scans of the addon folder and 12 top-level release zips completed with exit 0 and no detections reported. No Defender settings were changed. Restricted-context status access failed; approved access worked.

Static checks covered selected credential patterns, sensitive filenames/paths, package contents, asset metadata, and relevant Lua APIs. They do not prove the absence of all secrets, exploitability, maliciously crafted assets, or vulnerabilities in dependencies/client parsers. Upstream dependency authenticity and Git history were not fully audited. No uploads to public scanning services, release publication/removal, or visibility changes were performed. A later authorized cleanup corrected the LICENSE heading to L's Tweeks and normalized its line endings to LF; license wording otherwise remains unchanged. The rebuilt zip matched all 153 current payload files and passed package verification and a fresh non-remediating Defender scan. Packaging stages exclusively in repository scratch and cleans normal runs on success or failure.

Recheck the actual artifact after any changes; this fingerprint applies only to the file named above. The directory-junction workflow is a development installation choice, not an added capability in the public release.

## Superseded Preparation Candidate
Superseded unfinished preparation zip (no longer retained): releases/LsTweeks-00.24.00.zip
SHA256: 79f83fb0059fcdc648325afee7292d6155fb2c7fc3338b8e21f2ada67bcc8f48

All 153 files from the previously committed zip remain byte-identical. The only addition is LsTweeks/release_tests_asrun.md, containing the full master procedure snapshot, its checked hash, source/policy provenance, actual automated results, and pending acceptance. All 154 package entries match their source files. The record is not TOC-loaded. Package verification and record-version invariants passed; all 28 headless suites, full fast validation, full LuaLS with the recorded reference snapshot, packaging regression checks, and policy-checker regression tests passed. The policy receipt writer's CRLF defect was corrected in both repositories with a regression assertion.

This is a preparation candidate, not a newly approved public release. Source checkpoint 0e4e803fb4e8c40f97e295e01d9db9ae952fbe4c has additional uncommitted process/tooling and release-record changes. Distribution-rights review, remaining privacy decisions, physical installation/fresh-settings/upgrade acceptance, normal gameplay, and CurseForge project/submission remain pending in the embedded record.

A non-remediating Defender custom scan of the earlier preparation zip (SHA256 a0abaaa369422d7724364873cd3cc88833a8e63a52ad76adb56bc1c0fed3a285, before the requested as-run filename correction) returned exit 0 but explicitly reported the zip was skipped. This is SKIPPED, not a fresh malware pass. Relevant settings showed antivirus enabled, archive scanning enabled, no zip-extension exclusion, and no matching path exclusion; the reason for skipping was not established. No protection settings were changed. Obtain a completed scan before claiming fresh antivirus coverage. The prior screening/scan evidence above remains historical and scoped to its recorded artifact.

Final zip/hash and post-seal observations are recorded here rather than inserted back into the zip, which would change its identity. Do not amend an already shipped archive to backfill later events. No upload, push, tag, or publication was performed.

Workflow correction November 5: the unfinished preparation zip was superseded by restoring the exact previously committed release zip. No new release is being produced until the current as-run passes all applicable pre-packaging checks. The preparation hashes above are historical and no longer identify the local current zip. Retired setup-tool results and the redundant payload fingerprint were removed from the working as-run; valid test evidence was retained.

Current retained zip is the exact earlier committed artifact; SHA256 9e83eda1f0a88956f3dd3a64155f53efbd7d1981f2b48d89addc1c5f12efbb65. The current working as-run is not yet packaged.
