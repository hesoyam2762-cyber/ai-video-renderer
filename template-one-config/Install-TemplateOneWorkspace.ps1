[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$DestinationRoot
)

$ErrorActionPreference = 'Stop'

$sourceRoot = $PSScriptRoot
$destination = [System.IO.Path]::GetFullPath($DestinationRoot).TrimEnd('\')
$profileRoot = [System.IO.Path]::GetFullPath($env:USERPROFILE).TrimEnd('\')
$driveRoot = [System.IO.Path]::GetPathRoot($destination).TrimEnd('\')

if ($destination -eq $profileRoot -or $destination -eq $driveRoot) {
    throw "Refusing broad Template One destination: $destination"
}

New-Item -ItemType Directory -Force -Path $destination | Out-Null

$agentsDestination = Join-Path $destination 'AGENTS.md'
if (-not (Test-Path -LiteralPath $agentsDestination)) {
    Copy-Item -LiteralPath (Join-Path $sourceRoot 'AGENTS.md') -Destination $agentsDestination
} else {
    Copy-Item -LiteralPath (Join-Path $sourceRoot 'AGENTS.md') -Destination (Join-Path $destination 'AGENTS.template-one.md') -Force
}

Copy-Item -LiteralPath (Join-Path $sourceRoot 'pipeline') -Destination (Join-Path $destination 'pipeline') -Recurse -Force
Copy-Item -LiteralPath (Join-Path $sourceRoot 'project-skills') -Destination (Join-Path $destination 'project-skills') -Recurse -Force

& (Join-Path $destination 'pipeline\Initialize-TemplateOneMachine.ps1') -WorkspaceRoot $destination -InstallSkill
