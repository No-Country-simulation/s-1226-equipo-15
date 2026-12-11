param(
  [string]$Owner = "No-Country-simulation",
  [string]$Repo  = "s-1226-equipo-15",
  [string]$Branch = "main"
)

if (-not $env:GITHUB_TOKEN) {
  throw "Define GITHUB_TOKEN con permiso administration:write antes de ejecutar."
}

$headers = @{
  Authorization = "Bearer $env:GITHUB_TOKEN"
  Accept = "application/vnd.github+json"
  "X-GitHub-Api-Version" = "2026-11-28"
}
$uri = "https://api.github.com/repos/$Owner/$Repo/branches/$Branch/protection"

$body = @{
  required_status_checks = @{
    strict = $true
    contexts = @("backend (lint, tipos, tests y build)")
  }
  enforce_admins = $false
  required_pull_request_reviews = @{
    required_approving_review_count = 1
    dismiss_stale_reviews = $true
    require_code_owner_reviews = $false
  }
  restrictions = $null
  allow_force_pushes = $false
  allow_deletions = $false
} | ConvertTo-Json -Depth 8

Invoke-RestMethod -Uri $uri -Method Put -Headers $headers -Body $body -ContentType "application/json"
Write-Output "Proteccion aplicada a $Branch en $Owner/$Repo."