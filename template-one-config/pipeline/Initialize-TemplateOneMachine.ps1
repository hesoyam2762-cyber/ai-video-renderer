[CmdletBinding()]
param(
    [string]$WorkspaceRoot = (Split-Path -Parent $PSScriptRoot),
    [switch]$InstallSkill
)

$ErrorActionPreference = 'Stop'

$workspace = [System.IO.Path]::GetFullPath($WorkspaceRoot).TrimEnd('\')
$canonicalSkill = Join-Path $workspace 'project-skills\template-one-video-production'
$installedSkill = Join-Path $env:USERPROFILE '.codex\skills\template-one-video-production'
$geminiSecret = Join-Path $env:USERPROFILE '.codex\secrets\gemini-video-tts.dpapi'
$youtubeAuth = Join-Path $env:APPDATA 'AveroVideoPipeline\YouTube'
$youtubeClient = Join-Path $youtubeAuth 'client_secret.json'
$youtubeToken = Join-Path $youtubeAuth 'token.json'
$credentialMapPath = Join-Path $workspace 'pipeline\credential-map.json'

if (-not (Test-Path -LiteralPath (Join-Path $workspace 'AGENTS.md'))) {
    throw "Template One workspace validation failed: AGENTS.md is missing under $workspace"
}
if (-not (Test-Path -LiteralPath $credentialMapPath)) {
    throw "Credential map is missing: $credentialMapPath"
}

$credentialMap = Get-Content -LiteralPath $credentialMapPath -Raw | ConvertFrom-Json
$expectedGitHubAccount = [string]$credentialMap.services.github.account
$expectedGitHubRepository = [string]$credentialMap.services.github.repository
if (-not (Test-Path -LiteralPath (Join-Path $canonicalSkill 'SKILL.md'))) {
    throw "Canonical Template One skill is missing: $canonicalSkill"
}

if ($InstallSkill) {
    $skillRoot = Split-Path -Parent $installedSkill
    New-Item -ItemType Directory -Force -Path $skillRoot | Out-Null
    if (Test-Path -LiteralPath $installedSkill) {
        Remove-Item -LiteralPath $installedSkill -Recurse -Force
    }
    Copy-Item -LiteralPath $canonicalSkill -Destination $installedSkill -Recurse -Force
}

$ghCommand = Get-Command gh -ErrorAction SilentlyContinue
$ghAuthenticated = $false
$ghExpectedAccountActive = $false
$ghRepositoryReachable = $false
if ($ghCommand) {
    & $ghCommand.Source auth status --hostname github.com 2>$null | Out-Null
    $ghAuthenticated = $LASTEXITCODE -eq 0
    if ($ghAuthenticated) {
        $activeGitHubAccount = (& $ghCommand.Source api user --jq '.login' 2>$null).Trim()
        $ghExpectedAccountActive = $activeGitHubAccount -eq $expectedGitHubAccount
        if ($ghExpectedAccountActive) {
            & $ghCommand.Source repo view $expectedGitHubRepository --json nameWithOwner 2>$null | Out-Null
            $ghRepositoryReachable = $LASTEXITCODE -eq 0
        }
    }
}

$checks = [ordered]@{
    workspace = $workspace
    canonical_skill_present = Test-Path -LiteralPath (Join-Path $canonicalSkill 'SKILL.md')
    installed_skill_present = Test-Path -LiteralPath (Join-Path $installedSkill 'SKILL.md')
    gemini_tts_secret_present = Test-Path -LiteralPath $geminiSecret
    youtube_client_present = Test-Path -LiteralPath $youtubeClient
    youtube_token_present = Test-Path -LiteralPath $youtubeToken
    github_cli_present = [bool]$ghCommand
    github_authenticated = $ghAuthenticated
    github_expected_account = $expectedGitHubAccount
    github_expected_account_active = $ghExpectedAccountActive
    github_repository = $expectedGitHubRepository
    github_repository_reachable = $ghRepositoryReachable
    colab_optional = $true
}

$checks['ready_for_default_template_one'] =
    $checks.canonical_skill_present -and
    $checks.installed_skill_present -and
    $checks.gemini_tts_secret_present -and
    $checks.youtube_client_present -and
    $checks.youtube_token_present -and
    $checks.github_authenticated -and
    $checks.github_expected_account_active -and
    $checks.github_repository_reachable

$checks | ConvertTo-Json -Depth 4
