param()

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$canonicalSkill = Join-Path $repositoryRoot 'project-skills\director-protocol-v3'
$protocol = Join-Path $repositoryRoot 'director-protocol-v3\AGENTS.md'
$installedRoot = Join-Path $env:USERPROFILE '.codex\skills'
$installedSkill = Join-Path $installedRoot 'director-protocol-v3'

if (-not (Test-Path -LiteralPath $protocol -PathType Leaf)) {
    throw "Director Protocol v3 is missing: $protocol"
}
if (-not (Test-Path -LiteralPath (Join-Path $canonicalSkill 'SKILL.md') -PathType Leaf)) {
    throw "Canonical project skill is missing: $canonicalSkill"
}

New-Item -ItemType Directory -Path $installedRoot -Force | Out-Null
New-Item -ItemType Directory -Path $installedSkill -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $canonicalSkill 'SKILL.md') -Destination (Join-Path $installedSkill 'SKILL.md') -Force
New-Item -ItemType Directory -Path (Join-Path $installedSkill 'agents') -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $canonicalSkill 'agents\openai.yaml') -Destination (Join-Path $installedSkill 'agents\openai.yaml') -Force

[pscustomobject]@{
    repository = $repositoryRoot
    protocol_present = $true
    installed_skill = $installedSkill
    ready = $true
} | ConvertTo-Json

