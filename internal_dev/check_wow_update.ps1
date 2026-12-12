# Run the project Retail assessment from any working directory.
[CmdletBinding(DefaultParameterSetName='Check')]
param(
    [Parameter(ParameterSetName='Check')][switch]$Offline,
    [Parameter(ParameterSetName='Check')][string]$Base,
    [Parameter(Mandatory,ParameterSetName='Promote')][ValidatePattern('^[0-9a-f]{40}$')][string]$Accept
)
$ErrorActionPreference = 'Stop'
if ($Accept) {
    & (Join-Path $PSScriptRoot 'tests_tools/sync_wow_api_reference.ps1') -Channel live -Accept $Accept
    exit $LASTEXITCODE
}
$python = Join-Path $PSScriptRoot '../.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) {
    $python = (Get-Command python -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
}
$options = @()
if ($Offline) { $options += '--offline' }
if ($Base) { $options += @('--base', $Base) }
& $python -B (Join-Path $PSScriptRoot 'tests_tools/review_retail.py') @options
exit $LASTEXITCODE
