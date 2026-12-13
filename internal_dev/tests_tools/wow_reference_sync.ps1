# Shared WoW reference lifecycle. The host entry point supplies paths and annotation options.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$CacheRoot,
    [Parameter(Mandatory)][string]$Wrapper,
    [string]$TocPath,
    [string]$PinFile,
    [switch]$ValidateOnly,
    $ReviewedInputs,
    [hashtable]$AnnotationOptions = @{},
    [ValidateSet('live','ptr')][string]$Channel = 'live',
    [switch]$StatusOnly,
    [switch]$CompactStatus,
    [string]$Accept,
    [switch]$AllowInterfaceMismatch,
    [string]$SourceRepository,
    [switch]$SkipAnnotations
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'wow_reference_git.ps1')
$sourceRepo = if ($SourceRepository) { $SourceRepository } else { 'https://github.com/Gethe/wow-ui-source.git' }
$sourceRoot = Join-Path $CacheRoot $Channel
$statePath = Join-Path $CacheRoot "sync-state-$Channel.json"
$annotationStatePath = Join-Path $CacheRoot "annotation-state-$Channel.json"
$annotationScript = Join-Path $PSScriptRoot 'sync_wow_annotations.ps1'
$stage = Join-Path $CacheRoot "candidate-$Channel"
$tree = Join-Path $stage $Channel

#region NATIVE COMMANDS
# Propagate Git failures from both visible and captured commands.
function Invoke-NativeVisible {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Command,

        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )

    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Command failed with exit code $LASTEXITCODE."
    }
}

function Invoke-NativeCapture {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Command,

        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )

    $output = & $Command @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Command failed with exit code $LASTEXITCODE."
    }

    return @($output)
}

#endregion NATIVE COMMANDS

#region REFERENCE STATUS
# Derive the interface, maintain receipts and describe the selected checkout.
function Get-TocInterfaces {
    if (-not $tocPath -or -not (Test-Path -LiteralPath $tocPath -PathType Leaf)) {
        throw "AddOn TOC file was not found: $tocPath"
    }

    foreach ($line in [System.IO.File]::ReadAllLines($tocPath)) {
        if ($line -notmatch "^##\s+Interface:\s*(.+)$") { continue }

        $interfaces = @($Matches[1] -split "[,\s]+" | Where-Object { $_ -match "^\d+$" })
        if ($interfaces.Count -eq 0) {
            throw "No numeric interface values found in: $tocPath"
        }
        return $interfaces
    }

    throw "No Interface declaration found in: $tocPath"
}

function Convert-WowVersionToInterface {
    param([Parameter(Mandatory = $true)][string]$Version)

    if ($Version -notmatch "^(\d+)\.(\d+)\.(\d+)(?:\.|$)") {
        throw "Could not derive an interface number from WoW version '$Version'."
    }

    return "{0:D2}{1:D2}{2:D2}" -f [int]$Matches[1], [int]$Matches[2], [int]$Matches[3]
}

function Get-SyncState {
    if (-not (Test-Path -LiteralPath $statePath -PathType Leaf)) { return $null }

    try {
        return Get-Content -Raw -LiteralPath $statePath | ConvertFrom-Json
    }
    catch {
        throw "Could not read API reference sync receipt: $statePath"
    }
}

function Get-SourceInfo {
    if (-not (Test-Path -LiteralPath $sourceRoot -PathType Container)) {
        return $null
    }

    $gitMarker = Join-Path $sourceRoot ".git"
    if (-not (Test-Path -LiteralPath $gitMarker)) {
        throw "API source path exists but is not a Git checkout: $sourceRoot"
    }

    $versionPath = Join-Path $sourceRoot "version.txt"
    if (-not (Test-Path -LiteralPath $versionPath -PathType Leaf)) {
        throw "API source checkout has no version.txt: $sourceRoot"
    }

    $commit = @(Invoke-NativeCapture -Command "git" -Arguments @("-C", $sourceRoot, "rev-parse", "HEAD"))[0]
    $commitDate = @(Invoke-NativeCapture -Command "git" -Arguments @("-C", $sourceRoot, "log", "-1", "--format=%cI"))[0]
    $version = [System.IO.File]::ReadAllText($versionPath).Trim()
    $sourceInterface = Convert-WowVersionToInterface -Version $version
    $tocInterfaces = @(Get-TocInterfaces)

    return [pscustomobject]@{
        Path = $sourceRoot
        Version = $version
        Interface = $sourceInterface
        TocInterfaces = $tocInterfaces
        InterfaceMatchesToc = $tocInterfaces -contains $sourceInterface
        Commit = $commit
        CommitDate = $commitDate
    }
}

function Write-SyncState {
    param(
        [Parameter(Mandatory = $true)]$Source
    )

    if (-not (Test-Path -LiteralPath $cacheRoot)) {
        New-Item -ItemType Directory -Path $cacheRoot | Out-Null
    }

    $state = [ordered]@{
        schemaVersion = 2
        refreshedAtUtc = [DateTime]::UtcNow.ToString("o")
        channel = $Channel
        sourceVersion = $Source.Version
        sourceInterface = $Source.Interface
        sourceCommit = $Source.Commit
        sourceCommitDate = $Source.CommitDate
        tocInterfaces = @($Source.TocInterfaces)
    }
    $json = $state | ConvertTo-Json -Depth 3
    $utf8NoBom = [System.Text.UTF8Encoding]::new($false)
    [System.IO.File]::WriteAllText($statePath, $json + "`n", $utf8NoBom)
}

function Write-ReferenceStatus {
    $source = Get-SourceInfo
    $state = Get-SyncState
    $annotationState = if (Test-Path -LiteralPath $annotationStatePath -PathType Leaf) {
        Get-Content -LiteralPath $annotationStatePath -Raw | ConvertFrom-Json
    } else { $null }
    $annotationGeneratedUtc = if ($annotationState -and $annotationState.generatedAtUtc -is [DateTime]) {
        $annotationState.generatedAtUtc.ToUniversalTime().ToString("o")
    } elseif ($annotationState) { [string]$annotationState.generatedAtUtc } else { $null }
    $refreshUtc = if ($state -and $state.refreshedAtUtc -is [DateTime]) {
        $state.refreshedAtUtc.ToUniversalTime().ToString("o")
    }
    elseif ($state) {
        [string]$state.refreshedAtUtc
    }
    else {
        $null
    }

    if($annotationState -and $source -and $annotationState.sourceCommit -ne $source.Commit){
        Write-Warning 'Generated annotations do not match the current source checkout; refresh before LuaLS.'
    }
    if ($CompactStatus) {
        $annotationSummary = if ($annotationState) { $annotationState.generatorCommit.Substring(0, 8) } else { "missing" }
        if ($source) {
            $match = if ($source.InterfaceMatchesToc) { "toc-match" } else { "TOC-MISMATCH" }
            $receipt = if ($state) { $refreshUtc } else { "missing-receipt" }
            Write-Output "WoW API reference: $Channel $($source.Version) $($source.Commit.Substring(0, 8)) $match; refreshed=$receipt; annotations=$annotationSummary"
            if ($state -and $state.sourceCommit -ne $source.Commit) {
                Write-Warning "The source checkout commit differs from its last successful refresh receipt."
            }
        }
        else {
            Write-Output "WoW API reference: $Channel source missing; annotations=$annotationSummary"
        }
        return
    }

    Write-Output "WoW UI source ($Channel)"
    if ($source) {
        Write-Output "  Client: $($source.Version)"
        $tocMatch = if ($source.InterfaceMatchesToc) { "match" } else { "MISMATCH" }
        Write-Output "  Interface: $($source.Interface) ($tocMatch; TOC: $($source.TocInterfaces -join ', '))"
        Write-Output "  Commit: $($source.Commit)"
        Write-Output "  Commit date: $($source.CommitDate)"
        Write-Output "  Path: $($source.Path)"
    }
    else {
        Write-Output "  Missing: run this script without -StatusOnly to create it."
    }

    Write-Output ""
    Write-Output "Refresh receipt"
    if ($state) {
        Write-Output "  Last success: $refreshUtc"
        Write-Output "  Recorded commit: $($state.sourceCommit)"
        if ($source -and $state.sourceCommit -ne $source.Commit) {
            Write-Warning "The source checkout commit differs from its last successful refresh receipt."
        }
    }
    else {
        Write-Output "  Missing"
    }

    Write-Output ""
    if ($annotationState) {
        Write-Output "Generated LuaLS annotations"
        Write-Output "  Generated: $annotationGeneratedUtc"
        Write-Output "  WoW source: $($annotationState.sourceCommit)"
        Write-Output "  Ketho generator: $($annotationState.generatorCommit)"
        Write-Output "  Local generator wrapper: $($annotationState.wrapperHash)"
        Write-Output "  BlizzardInterfaceResources: $($annotationState.blizzardResourcesCommit)"
        Write-Output "  FrameXML annotations: $($annotationState.frameXmlCommit)"
    }
    else {
        Write-Output "Generated LuaLS annotations: missing"
    }

    if ($source -and -not $source.InterfaceMatchesToc) {
        Write-Warning "The $Channel source interface $($source.Interface) is not declared in $tocPath ($($source.TocInterfaces -join ', '))."
    }

}
#endregion REFERENCE STATUS

#region SYNC
# Keep the active checkout in place until acceptance.
if ($ValidateOnly -and ($Accept -or $StatusOnly)) { throw 'Validation must run separately.' }
if ($StatusOnly) {
    if ($Accept) { throw 'Choose either status or acceptance.' }
    Write-ReferenceStatus
    if (Test-Path -LiteralPath $tree) {
        Write-Output "Pending $Channel candidate: $(Invoke-WowGit $tree @('rev-parse','HEAD'))"
    }
    exit 0
}
foreach ($entry in $cacheRoot,$sourceRoot,$stage,$tree) { Assert-WowCacheEntry $entry }
if (Test-Path -LiteralPath (Join-Path $stage 'promoting')) { throw "Inspect interrupted promotion in $stage/promoting." }
if (($Accept -or $ValidateOnly) -and !(Test-Path -LiteralPath $sourceRoot)) { throw 'No local reference to promote.' }

if (Test-Path -LiteralPath $sourceRoot) {
    if (-not (Test-Path -LiteralPath (Join-Path $sourceRoot ".git"))) {
        throw "Refusing to replace non-Git API source path: $sourceRoot"
    }

    $origin = @(Invoke-NativeCapture -Command "git" -Arguments @("-C", $sourceRoot, "remote", "get-url", "origin"))[0]
    $originNormalized = $origin.TrimEnd("/")
    $sourceRepoWithoutSuffix = $sourceRepo -replace "\.git$", ""
    if ($originNormalized -notin @($sourceRepo, $sourceRepoWithoutSuffix)) {
        throw "Unexpected API source origin '$origin' at $sourceRoot"
    }

    $branch = @(Invoke-NativeCapture -Command "git" -Arguments @("-C", $sourceRoot, "branch", "--show-current"))[0]
    if ($branch -ne $Channel) {
        throw "API source checkout is on '$branch', expected '$Channel': $sourceRoot"
    }

    $dirty = @(Invoke-NativeCapture -Command "git" -Arguments @("-C", $sourceRoot, "status", "--porcelain"))
    if ($dirty.Count -gt 0) {
        throw "API source checkout has local changes; refusing to update: $sourceRoot"
    }

    if ($ValidateOnly) {
        $root = $cacheRoot
        if (Test-Path -LiteralPath $tree) {
            Assert-CandidateTree $sourceRoot $tree
            $root = $stage
        }
        Get-ValidatedWowReference $root $Channel $Wrapper | ConvertTo-Json -Depth 5
        exit 0
    }
    if ($Accept) {
        Confirm-WowReference $cacheRoot $Channel $Accept $wrapper $pinFile $ReviewedInputs
        exit 0
    }
    $fetch = @('fetch','--no-tags')
    if ((Invoke-WowGit $sourceRoot @('rev-parse','--is-shallow-repository')) -eq 'true') {
        Write-Output 'Converting the existing shallow source to single-branch history.'
        $fetch += '--unshallow'
    }
    Invoke-WowGit $sourceRoot ($fetch + @('origin',"refs/heads/${Channel}:refs/remotes/origin/$Channel")) | Out-Null
} else {
    New-Item -ItemType Directory -Path $cacheRoot -Force | Out-Null
    Invoke-NativeVisible -Command git -Arguments @('clone','--no-tags','--single-branch','--branch',$Channel,$sourceRepo,$sourceRoot)
    if ($pinFile) {
        $pinned = (Get-Content -LiteralPath $pinFile -Raw | ConvertFrom-Json).reviewed
        if ($pinned -notmatch '^[a-f0-9]{40}$') { throw 'Invalid project source checkpoint.' }
        Invoke-WowGit $sourceRoot @('merge-base','--is-ancestor',$pinned,'HEAD') | Out-Null
        # Only the newly cloned local branch is initialized at the reviewed checkpoint.
        Invoke-WowGit $sourceRoot @('switch','-C',$Channel,$pinned) | Out-Null
    }
}
$current = Invoke-WowGit $sourceRoot @('rev-parse','HEAD')
$target = Invoke-WowGit $sourceRoot @('rev-parse',"origin/$Channel")
Invoke-WowGit $sourceRoot @('merge-base','--is-ancestor',$current,$target) | Out-Null
if ($pinFile -and (Get-Content -LiteralPath $pinFile -Raw | ConvertFrom-Json).reviewed -ne $current) {
    throw 'The active source differs from the project checkpoint. Inspect the checkout before continuing.'
}
$hasAnnotations = Test-Path -LiteralPath $annotationStatePath -PathType Leaf
$needsStage = ($target -ne $current) -or (Test-Path -LiteralPath $tree)
if (!$needsStage -and !$SkipAnnotations -and $hasAnnotations) {
    $needsStage = Test-WowInputsChanged $annotationStatePath $wrapper $Channel
}
if ($needsStage) {
    Set-WowReviewTree $sourceRoot $tree $target
    $cacheRoot = $stage
    $sourceRoot = $tree
    $statePath = Join-Path $stage "sync-state-$Channel.json"
    $annotationStatePath = Join-Path $stage "annotation-state-$Channel.json"
    Write-Output "Review candidate $target. Accepted source remains $current."
} else {
    Write-Output "Already up to date: $current"
}

$refreshedSource = Get-SourceInfo
if (-not $refreshedSource.InterfaceMatchesToc -and -not $AllowInterfaceMismatch) {
    throw "The $Channel source interface $($refreshedSource.Interface) is not declared in $tocPath ($($refreshedSource.TocInterfaces -join ', ')). Use -AllowInterfaceMismatch only for an intentional newer-patch compatibility review or future-channel research; confirm the target channel/build first. This prepares references without declaring addon support."
}
Write-SyncState -Source $refreshedSource

if (-not $SkipAnnotations -and ($needsStage -or !$hasAnnotations)) {
    Write-Output ""
    & $annotationScript -Channel $Channel -CacheDirectory $cacheRoot -SourceDirectory $sourceRoot @AnnotationOptions
    if ($LASTEXITCODE -ne 0) {
        throw "Annotation refresh failed with exit code $LASTEXITCODE."
    }
}

Write-Output ""
Write-ReferenceStatus
Write-Output ""
Write-Output "Search current API docs and FrameXML with:"
Write-Output "  rg -n '<API-or-symbol>' '$sourceRoot\Interface'"
#endregion SYNC
