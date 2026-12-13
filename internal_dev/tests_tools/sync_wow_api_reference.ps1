# LsTweeks layout and checkpoint settings for the local copy of the foundation updater.
[CmdletBinding()]
param(
    [ValidateSet("live", "ptr")]
    [string]$Channel = "live",

    [switch]$StatusOnly,
    [switch]$ValidateOnly,

    [switch]$CompactStatus,

    [string]$Accept,

    [switch]$AllowInterfaceMismatch,

    [Parameter(DontShow = $true)]
    [string]$SourceRepository,

    [Parameter(DontShow = $true)]
    [string]$CacheDirectory,

    [Parameter(DontShow = $true)]
    [string]$TocFile,

    [Parameter(DontShow = $true)]
    [switch]$SkipAnnotations
)

$ErrorActionPreference = "Stop"

$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$cache = if ($CacheDirectory) {
    $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($CacheDirectory)
} else {
    Join-Path $PSScriptRoot '.wow-api-source'
}
$toc = if ($TocFile) {
    $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($TocFile)
} else {
    Join-Path $repoRoot 'LsTweeks/LsTweeks.toc'
}
$config = @{
    CacheRoot = $cache
    TocPath = $toc
    Wrapper = Join-Path $PSScriptRoot 'lua_checks/kethos/generate_annotations.lua'
}
# Alternate channels and disposable fixture caches never advance the project's live pins.
if ($Channel -eq 'live' -and !$SourceRepository -and !$CacheDirectory) {
    if ($Accept) {
        $comparison = Get-Content -Raw -LiteralPath (Join-Path $repoRoot 'internal_dev/scratch/retail_changes.json') | ConvertFrom-Json
        if (!$comparison.candidate -or !$comparison.passed) { throw 'A successful candidate assessment is required.' }
        $config.ReviewedInputs = $comparison.annotations
    }
    $config.PinFile = Join-Path $repoRoot 'internal_dev/working_docs/update_reviews/reviewed_sources.json'
}
foreach ($key in 'CacheDirectory','TocFile') {
    $null = $PSBoundParameters.Remove($key)
}
& (Join-Path $PSScriptRoot 'wow_reference_sync.ps1') @config @PSBoundParameters
