$ErrorActionPreference = 'Stop'

if (-not (Get-Command gitleaks -ErrorAction SilentlyContinue)) {
    throw 'Gitleaks is not installed. Install it from https://github.com/gitleaks/gitleaks, then rerun this script.'
}
if (-not (Test-Path '.git')) {
    throw 'Run this script from the root of an initialized Git repository.'
}

$hookPath = Join-Path (git rev-parse --git-path hooks) 'pre-push'
$hook = @'
#!/bin/sh
set -eu
gitleaks git --pre-hook --redact --config .gitleaks.toml
'@
Set-Content -LiteralPath $hookPath -Value $hook -Encoding utf8
Write-Host "Installed local pre-push secret scan: $hookPath"
