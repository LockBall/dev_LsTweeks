# Git-backed Retail reference staging shared by the channel sync scripts.
#region SOURCE REVIEW
function Invoke-WowGit {
    param([string]$Repo, [string[]]$GitArgs)
    $output = & git -C $Repo @GitArgs
    if ($LASTEXITCODE) { throw "Git $($GitArgs[0]) failed in $Repo." }
    return $output
}

function Assert-WowCacheEntry([string]$Path) {
    $item = Get-Item -Force -LiteralPath $Path -ErrorAction SilentlyContinue
    if ($item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "Refusing linked reference cache entry: $Path"
    }
}

function Assert-CandidateTree([string]$Repo, [string]$Tree) {
    Assert-WowCacheEntry $Tree
    $common = Invoke-WowGit $Tree @('rev-parse','--path-format=absolute','--git-common-dir')
    if ([IO.Path]::GetFullPath($common) -ne [IO.Path]::GetFullPath((Join-Path $Repo '.git')) -or
        (Invoke-WowGit $Tree @('branch','--show-current')) -or
        (Invoke-WowGit $Tree @('status','--porcelain'))) {
        throw "Expected a clean, detached candidate belonging to $Repo."
    }
}

function Get-WowAnnotationSources([string]$Branch) {
    return [ordered]@{
        generatorCommit = @{ Repo = 'Ketho/vscode-wow-api'; Branch = 'master' }
        blizzardResourcesCommit = @{ Repo = 'Ketho/BlizzardInterfaceResources'; Branch = $Branch }
        frameXmlCommit = @{ Repo = 'NumyAddon/FramexmlAnnotations'; Branch = $Branch }
    }
}

function Test-WowInputsChanged([string]$Receipt, [string]$Wrapper, [string]$Branch) {
    $state = Get-Content -LiteralPath $Receipt -Raw | ConvertFrom-Json
    $root = Split-Path -Parent $Receipt
    if ($state.schemaVersion -ne 2 -or $state.channel -ne $Branch -or
        $state.sourceCommit -ne (Invoke-WowGit (Join-Path $root $Branch) @('rev-parse','HEAD')) -or
        !(Test-Path -LiteralPath (Join-Path $state.corePath 'Data/Enum.lua')) -or
        !(Test-Path -LiteralPath (Join-Path $state.corePath 'Blizzard_APIDocumentationGenerated/UnitAuraDocumentation.lua')) -or
        !(Test-Path -LiteralPath $state.frameXmlPath)) { return $true }
    if ((Get-FileHash -LiteralPath $Wrapper).Hash -ne $state.wrapperHash) { return $true }
    $sources = Get-WowAnnotationSources $Branch
    foreach ($key in $sources.Keys) {
        $ref = $sources[$key]
        $line = & git ls-remote --exit-code "https://github.com/$($ref.Repo).git" "refs/heads/$($ref.Branch)"
        if ($LASTEXITCODE) { throw "Cannot check annotation input $($ref.Repo)." }
        if (($line -split '\s+')[0] -ne $state.$key) { return $true }
    }
    return $false
}

function Set-WowReviewTree([string]$Repo, [string]$Tree, [string]$Target) {
    if (Test-Path -LiteralPath $Tree) {
        Assert-CandidateTree $Repo $Tree
        Invoke-WowGit $Tree @('switch','--detach',$Target) | Out-Null
    } else {
        Invoke-WowGit $Repo @('worktree','add','--detach',$Tree,$Target) | Out-Null
    }
}

function Get-ValidatedWowReference([string]$stage, [string]$Branch, [string]$Wrapper) {
    $tree = Join-Path $stage $Branch
    $sync = "sync-state-$Branch.json"
    $receipt = "annotation-state-$Branch.json"
    $generator = "ketho-$Branch"
    $frames = "framexml-annotations-$Branch"
    $components = @($generator,$frames,"blizzard-interface-resources-$Branch",$sync,$receipt)
    foreach ($name in $components) {
        Assert-WowCacheEntry (Join-Path $stage $name)
    }
    $source = Get-Content -LiteralPath (Join-Path $stage $sync) -Raw | ConvertFrom-Json
    $ann = Get-Content -LiteralPath (Join-Path $stage $receipt) -Raw | ConvertFrom-Json
    if ($source.schemaVersion -ne 2 -or $ann.schemaVersion -ne 2 -or
        $source.sourceCommit -ne (Invoke-WowGit $tree @('rev-parse','HEAD')) -or
        $source.sourceCommit -ne $ann.sourceCommit -or
        $ann.corePath -ne (Join-Path $stage "$generator/Annotations/Core") -or
        $ann.frameXmlPath -ne (Join-Path $stage $frames) -or
        $ann.sourceInterfacePath -ne (Join-Path $tree 'Interface') -or
        $ann.blizzardResourcesCommit -notmatch '^[0-9a-f]{40}$' -or
        $source.channel -ne $Branch -or $ann.channel -ne $Branch -or
        $ann.generatorCommit -ne (Invoke-WowGit (Join-Path $stage $generator) @('rev-parse','HEAD')) -or
        $ann.frameXmlCommit -ne (Invoke-WowGit (Join-Path $stage $frames) @('rev-parse','HEAD')) -or
        $ann.wrapperHash -ne (Get-FileHash -LiteralPath $Wrapper).Hash) {
        throw 'Candidate changed or receipts disagree. Review the exact staged commit again.'
    }
    $version = [IO.File]::ReadAllText((Join-Path $tree 'version.txt')).Trim()
    if ($source.sourceVersion -ne $version -or $version -notmatch '^\d+\.\d+\.\d+\.\d+$' -or $source.sourceInterface -ne (Convert-WowVersionToInterface $version)) {
        throw 'Candidate build does not match the receipt.'
    }
    foreach ($file in 'Data/Enum.lua','Blizzard_APIDocumentationGenerated/UnitAuraDocumentation.lua','Blizzard_APIDocumentationGenerated/CooldownViewerDocumentation.lua') {
        if (!(Test-Path -LiteralPath (Join-Path $stage "$generator/Annotations/Core/$file") -PathType Leaf)) {
            throw "Incomplete candidate annotations: $file"
        }
    }
    return @{ source = $source; annotations = $ann; declared = $source.sourceInterface -in @(Get-TocInterfaces) }
}
#endregion SOURCE REVIEW

#region PROMOTION
function Restore-WowPromotion($backup, $moves, $newReceipt, $activeLink, $madeLink, $PinFile, $changedPin) {
    if ($changedPin) { [IO.File]::Replace((Join-Path $backup 'prior-pins.json'),$PinFile,(Join-Path $backup 'rejected-pins.json')) }
    if ($madeLink) { [IO.Directory]::Delete($activeLink) }
    while ($moves.Count) {
        $pair = $moves.Pop()
        if ($pair[1] -eq $activeLink) { [IO.Directory]::Move($pair[0],$pair[1]) }
        else { Move-Item -LiteralPath $pair[0] -Destination $pair[1] }
    }
    [IO.File]::Delete($newReceipt)
    foreach ($file in 'pins.json','rejected-pins.json') { [IO.File]::Delete((Join-Path $backup $file)) }
    [IO.Directory]::Delete($backup)
}

function Complete-WowPromotion($backup, $repo, $tree, $stage, $Branch) {
    $generator = "ketho-$Branch"
    $frames = "framexml-annotations-$Branch"
    $sync = "sync-state-$Branch.json"
    $receipt = "annotation-state-$Branch.json"
    [IO.Directory]::Delete((Join-Path $backup 'candidate-link'))
    Invoke-WowGit $repo @('worktree','remove',$tree) | Out-Null
    # Reuse old generator checkouts on the next refresh. No second Blizzard tree remains.
    foreach ($name in $generator,$frames,"blizzard-interface-resources-$Branch") {
        $saved = Join-Path $backup $name
        if (Test-Path -LiteralPath $saved) {
            if ($name -eq $generator) {
                $oldLink = Join-Path $saved 'wow-ui-source'
                if (Test-Path -LiteralPath $oldLink) {
                    if ((Get-Item -LiteralPath $oldLink -Force).LinkType -ne 'Junction') { throw 'Inspect old generator link.' }
                    [IO.Directory]::Delete($oldLink)
                }
            }
            Move-Item -LiteralPath $saved -Destination (Join-Path $stage $name)
        }
    }
    [IO.File]::Delete((Join-Path $stage $receipt))
    foreach ($name in $sync,$receipt,'prior-pins.json') { [IO.File]::Delete((Join-Path $backup $name)) }
    [IO.Directory]::Delete($backup)
}

function Confirm-WowReference {
    param([string]$Cache, [string]$Branch, [string]$Target, [string]$Wrapper, [string]$PinFile, $ReviewedInputs)
    $repo = Join-Path $Cache $Branch
    $stage = Join-Path $Cache "candidate-$Branch"
    $tree = Join-Path $stage $Branch
    Assert-CandidateTree $repo $tree
    $current = Invoke-WowGit $repo @('rev-parse','HEAD')
    $sync = "sync-state-$Branch.json"
    $receipt = "annotation-state-$Branch.json"
    $validated = Get-ValidatedWowReference $stage $Branch $Wrapper
    $ann = $validated.annotations
    if (!$validated.declared) { throw 'Candidate build does not match declared TOC interfaces.' }
    if ($Target -notmatch '^[0-9a-f]{40}$' -or $Target -ne $ann.sourceCommit -or
        $Target -ne (Invoke-WowGit $repo @('rev-parse',"origin/$Branch"))) {
        throw 'Candidate changed. Review the exact staged commit again.'
    }
    Invoke-WowGit $repo @('merge-base','--is-ancestor',$current,$Target) | Out-Null
    $generator = "ketho-$Branch"
    $frames = "framexml-annotations-$Branch"
    $components = @($generator,$frames,"blizzard-interface-resources-$Branch",$sync,$receipt)
    foreach ($name in $components) { Assert-WowCacheEntry (Join-Path $Cache $name) }
    if ($PinFile) {
        foreach ($key in @('sourceCommit','wrapperHash') + @((Get-WowAnnotationSources $Branch).Keys)) {
            if (!$ReviewedInputs.$key -or $ReviewedInputs.$key -ne $ann.$key) {
                throw "Unreviewed candidate input: $key. Run the assessment again."
            }
        }
        Assert-WowCacheEntry $PinFile
        $pins = Get-Content -LiteralPath $PinFile -Raw | ConvertFrom-Json
        if ($pins.reviewed -ne $current) { throw 'Accepted source differs from the project checkpoint.' }
    }
    $oldLink = Join-Path $Cache "$generator/wow-ui-source"
    if (Test-Path -LiteralPath $oldLink) {
        $original = Get-Item -LiteralPath $oldLink -Force
        if ($original.LinkType -ne 'Junction' -or [IO.Path]::GetFullPath($original.Target) -ne $repo) {
            throw 'Unexpected active generator junction.'
        }
    }
    $link = Join-Path $stage "$generator/wow-ui-source"
    $junction = Get-Item -LiteralPath $link -Force
    if ($junction.LinkType -ne 'Junction' -or [IO.Path]::GetFullPath($junction.Target) -ne $tree) {
        throw 'Unexpected candidate generator junction.'
    }
    # Move only named cache entries. Restore them in reverse order if the fast-forward fails.
    $backup = Join-Path $stage 'promoting'
    New-Item -ItemType Directory -Path $backup -ErrorAction Stop | Out-Null
    $madeLink = $changedPin = $false
    $moves = [Collections.Generic.Stack[object]]::new()
    $newReceipt = Join-Path $backup 'relocated.json'
    $ann.sourceInterfacePath = Join-Path $repo 'Interface'
    $ann.corePath = Join-Path $Cache "$generator/Annotations/Core"
    $ann.frameXmlPath = Join-Path $Cache $frames
    [IO.File]::WriteAllText($newReceipt, ($ann | ConvertTo-Json) + [char]10)
    if ($PinFile -and $current -ne $Target) {
        $pins.previous = $current
        $pins.reviewed = $Target
        [IO.File]::WriteAllText((Join-Path $backup 'pins.json'), ($pins | ConvertTo-Json) + [char]10)
    }
    try {
        foreach ($name in $components) {
            $live = Join-Path $Cache $name
            $saved = Join-Path $backup $name
            $next = if ($name -eq $receipt) { $newReceipt } else { Join-Path $stage $name }
            if (Test-Path -LiteralPath $live) {
                Move-Item -LiteralPath $live -Destination $saved
                $moves.Push(@($saved,$live))
            }
            Move-Item -LiteralPath $next -Destination $live
            $moves.Push(@($live,$next))
        }
        $activeLink = Join-Path $Cache "$generator/wow-ui-source"
        [IO.Directory]::Move($activeLink,(Join-Path $backup 'candidate-link'))
        $moves.Push(@((Join-Path $backup 'candidate-link'),$activeLink))
        New-Item -ItemType Junction -Path $activeLink -Target $repo | Out-Null
        $madeLink = $true
        if ($PinFile -and $current -ne $Target) {
            [IO.File]::Replace((Join-Path $backup 'pins.json'),$PinFile,(Join-Path $backup 'prior-pins.json'))
            $changedPin = $true
        }
        Invoke-WowGit $repo @('merge','--ff-only',$Target) | Out-Null
    } catch {
        Restore-WowPromotion $backup $moves $newReceipt $activeLink $madeLink $PinFile $changedPin
        throw "Promotion failed. Accepted entries restored. $_"
    }
    Complete-WowPromotion $backup $repo $tree $stage $Branch
    Write-Output "Accepted $Branch reference $Target."
}
#endregion PROMOTION
