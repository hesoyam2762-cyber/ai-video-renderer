[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ExpectedAccount,

    [Parameter(Mandatory = $true)]
    [string]$DestinationRepository
)

$ErrorActionPreference = 'Stop'

$repoRoot = (git rev-parse --show-toplevel).Trim()
$gitDirRaw = (git rev-parse --git-dir).Trim()
$gitDir = if ([System.IO.Path]::IsPathRooted($gitDirRaw)) {
    [System.IO.Path]::GetFullPath($gitDirRaw)
} else {
    [System.IO.Path]::GetFullPath((Join-Path $repoRoot $gitDirRaw))
}
$indexPath = [System.IO.Path]::GetFullPath((Join-Path $gitDir 'slim-migration-index'))
$expectedPrefix = $gitDir + [System.IO.Path]::DirectorySeparatorChar

if (-not $indexPath.StartsWith($expectedPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw 'Temporary index escaped the repository metadata directory.'
}

if (Test-Path -LiteralPath $indexPath) {
    Remove-Item -LiteralPath $indexPath -Force
}

$login = (gh api user --jq '.login').Trim()
$userId = (gh api user --jq '.id').Trim()
if ($login -ne $ExpectedAccount) {
    throw "Unexpected active GitHub account: $login"
}

$noreply = "$userId+$login@users.noreply.github.com"
$previousIndex = $env:GIT_INDEX_FILE
$slimCommit = $null

try {
    $env:GIT_INDEX_FILE = $indexPath
    git read-tree --empty
    git add -- .github .gitignore AGENTS.md README.md director-protocol-v3 project-skills scripts template-one-config
    $tree = (git write-tree).Trim()

    $env:GIT_AUTHOR_NAME = $login
    $env:GIT_AUTHOR_EMAIL = $noreply
    $env:GIT_COMMITTER_NAME = $login
    $env:GIT_COMMITTER_EMAIL = $noreply
    $slimCommit = ('Initialize clean production renderer' | git commit-tree $tree).Trim()
    if (-not $slimCommit) {
        throw 'Failed to create clean migration commit.'
    }
} finally {
    if ($null -eq $previousIndex) {
        Remove-Item Env:GIT_INDEX_FILE -ErrorAction SilentlyContinue
    } else {
        $env:GIT_INDEX_FILE = $previousIndex
    }
    Remove-Item Env:GIT_AUTHOR_NAME, Env:GIT_AUTHOR_EMAIL, Env:GIT_COMMITTER_NAME, Env:GIT_COMMITTER_EMAIL -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $indexPath) {
        Remove-Item -LiteralPath $indexPath -Force
    }
}

git branch -f legacy-main main
git push --set-upstream origin "${slimCommit}:refs/heads/main"
git update-ref refs/heads/main $slimCommit
git reset --mixed $slimCommit
git branch --set-upstream-to=origin/main main
git config user.name $login
git config user.email $noreply

[pscustomobject]@{
    account = $login
    commit = $slimCommit
    repository = $DestinationRepository
    preserved_branch = 'legacy-main'
} | ConvertTo-Json
