[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$WorkspaceRoot,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[a-z0-9][a-z0-9-]{2,80}$')]
    [string]$NextProjectId,

    [switch]$Execute
)

$ErrorActionPreference = 'Stop'

$workspace = [System.IO.Path]::GetFullPath($WorkspaceRoot).TrimEnd('\')
$projectsRoot = [System.IO.Path]::GetFullPath((Join-Path $workspace 'projects')).TrimEnd('\')
$filmsRoot = [System.IO.Path]::GetFullPath((Join-Path $workspace 'github-renderer\films')).TrimEnd('\')
$pipelineRoot = [System.IO.Path]::GetFullPath((Join-Path $workspace 'pipeline')).TrimEnd('\')
$historyRoot = Join-Path $pipelineRoot 'project-history'
$manifestRoot = Join-Path $pipelineRoot 'cleanup-manifests'

if (-not (Test-Path -LiteralPath (Join-Path $workspace 'AGENTS.md'))) {
    throw "Workspace validation failed: AGENTS.md was not found under $workspace"
}
if (-not (Test-Path -LiteralPath $projectsRoot)) {
    throw "Projects directory was not found: $projectsRoot"
}

$protectedNames = @('_shared', '_templates', 'shared', 'templates')
$projectDirectories = Get-ChildItem -LiteralPath $projectsRoot -Directory | Where-Object {
    $_.Name -ne $NextProjectId -and
    $_.Name -notin $protectedNames -and
    -not $_.Name.StartsWith('_')
}

$deleteTargets = [System.Collections.Generic.List[string]]::new()
$preserveRecords = [System.Collections.Generic.List[object]]::new()

foreach ($project in $projectDirectories) {
    $projectPath = [System.IO.Path]::GetFullPath($project.FullName).TrimEnd('\')
    if (-not $projectPath.StartsWith($projectsRoot + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Unsafe project path escaped projects root: $projectPath"
    }

    $recordDirectory = Join-Path $historyRoot $project.Name
    $recordFiles = @(
        'creative-plan.json',
        'youtube-upload.json',
        'final-review.md',
        'rights-ledger.csv',
        'performance-review.md'
    )
    $availableRecords = foreach ($recordFile in $recordFiles) {
        $source = Join-Path $projectPath $recordFile
        if (Test-Path -LiteralPath $source) {
            [pscustomobject]@{ Source = $source; Name = $recordFile }
        }
    }
    $preserveRecords.Add([pscustomobject]@{
        ProjectId = $project.Name
        Destination = $recordDirectory
        Files = @($availableRecords)
    })
    $deleteTargets.Add($projectPath)

    $filmPath = [System.IO.Path]::GetFullPath((Join-Path $filmsRoot $project.Name)).TrimEnd('\')
    if ((Test-Path -LiteralPath $filmPath) -and $filmPath.StartsWith($filmsRoot + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
        $deleteTargets.Add($filmPath)
    }

    $originsManifest = Join-Path $projectPath 'generated-asset-origins.json'
    if (Test-Path -LiteralPath $originsManifest) {
        $generatedRoot = [System.IO.Path]::GetFullPath((Join-Path $env:USERPROFILE '.codex\generated_images')).TrimEnd('\')
        $origins = Get-Content -LiteralPath $originsManifest -Raw | ConvertFrom-Json
        foreach ($origin in @($origins)) {
            $originPath = [System.IO.Path]::GetFullPath([string]$origin)
            if ($originPath.StartsWith($generatedRoot + '\', [System.StringComparison]::OrdinalIgnoreCase) -and (Test-Path -LiteralPath $originPath -PathType Leaf)) {
                $deleteTargets.Add($originPath)
            }
        }
    }
}

$uniqueTargets = @($deleteTargets | Sort-Object -Unique)
$timestamp = Get-Date -Format 'yyyy-MM-dd-HHmmss'
$manifestPath = Join-Path $manifestRoot "$timestamp-before-$NextProjectId.json"
$manifest = [ordered]@{
    created_at = (Get-Date).ToString('o')
    next_project_id = $NextProjectId
    mode = if ($Execute) { 'execute' } else { 'preview' }
    delete_targets = $uniqueTargets
    preserved_records = @($preserveRecords | ForEach-Object {
        [ordered]@{
            project_id = $_.ProjectId
            destination = $_.Destination
            files = @($_.Files | ForEach-Object Source)
        }
    })
}

if (-not $Execute) {
    $manifest | ConvertTo-Json -Depth 8
    exit 0
}

New-Item -ItemType Directory -Force -Path $historyRoot, $manifestRoot | Out-Null
foreach ($record in $preserveRecords) {
    if ($record.Files.Count -gt 0) {
        New-Item -ItemType Directory -Force -Path $record.Destination | Out-Null
        foreach ($file in $record.Files) {
            Copy-Item -LiteralPath $file.Source -Destination (Join-Path $record.Destination $file.Name) -Force
        }
    }
}

$manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8

foreach ($target in $uniqueTargets) {
    $resolved = [System.IO.Path]::GetFullPath($target).TrimEnd('\')
    $safeProjectChild = $resolved.StartsWith($projectsRoot + '\', [System.StringComparison]::OrdinalIgnoreCase)
    $safeFilmChild = $resolved.StartsWith($filmsRoot + '\', [System.StringComparison]::OrdinalIgnoreCase)
    $generatedRoot = [System.IO.Path]::GetFullPath((Join-Path $env:USERPROFILE '.codex\generated_images')).TrimEnd('\')
    $safeGeneratedFile = $resolved.StartsWith($generatedRoot + '\', [System.StringComparison]::OrdinalIgnoreCase) -and (Test-Path -LiteralPath $resolved -PathType Leaf)
    if (-not ($safeProjectChild -or $safeFilmChild -or $safeGeneratedFile)) {
        throw "Refusing unsafe cleanup target: $resolved"
    }
    if ($resolved -eq (Join-Path $projectsRoot $NextProjectId)) {
        throw "Refusing to delete the next project: $resolved"
    }
    if (Test-Path -LiteralPath $resolved) {
        Remove-Item -LiteralPath $resolved -Recurse -Force
    }
}

[ordered]@{
    manifest = $manifestPath
    deleted = $uniqueTargets
    preserved_history_root = $historyRoot
} | ConvertTo-Json -Depth 6
