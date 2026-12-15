<#
.SYNOPSIS
    Install or update the Final Finance Family (FamFin) plugin, gateway outbox hook,
    and WhatsApp skill into the local Hermes Agent home directory.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\hermes\install-local.ps1
#>
[CmdletBinding()]
param(
    [string]$HermesHome = "$env:LOCALAPPDATA\hermes",
    [switch]$SkipConfigPatch
)

$ErrorActionPreference = 'Stop'

$RepoHermesDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=== FamFin -> Hermes Local Installer ===" -ForegroundColor Cyan
Write-Host "Source : $RepoHermesDir"
Write-Host "Target : $HermesHome"

if (-not (Test-Path $HermesHome)) {
    throw "Hermes home directory not found at '$HermesHome'. Install Hermes Agent first or pass -HermesHome."
}

# 1. Copy plugin, hook, and skill
$mappings = @(
    @{ Src = Join-Path $RepoHermesDir "plugins\famfin";          Dst = Join-Path $HermesHome "plugins\famfin" },
    @{ Src = Join-Path $RepoHermesDir "hooks\famfin-outbox";     Dst = Join-Path $HermesHome "hooks\famfin-outbox" },
    @{ Src = Join-Path $RepoHermesDir "skills\famfin-whatsapp";  Dst = Join-Path $HermesHome "skills\famfin-whatsapp" }
)

foreach ($m in $mappings) {
    if (-not (Test-Path $m.Src)) {
        throw "Missing source folder: $($m.Src)"
    }
    $parentDir = Split-Path -Parent $m.Dst
    if (-not (Test-Path $parentDir)) {
        New-Item -ItemType Directory -Path $parentDir -Force | Out-Null
    }
    if (Test-Path $m.Dst) {
        Remove-Item -Path $m.Dst -Recurse -Force
    }
    Copy-Item -Path $m.Src -Destination $m.Dst -Recurse -Force
    # Keep installed copy lean (remove __pycache__ if any)
    Get-ChildItem -Path $m.Dst -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "[OK] Installed: $($m.Dst)" -ForegroundColor Green
}

# 2. Ensure 'famfin' toolset is enabled in platform_toolsets.whatsapp in config.yaml
$configPath = Join-Path $HermesHome "config.yaml"
if (-not $SkipConfigPatch -and (Test-Path $configPath)) {
    $raw = Get-Content -Path $configPath -Raw -Encoding UTF8
    if ($raw -match "(?m)^(\s*whatsapp:\s*\[)([^\]]*)(\])") {
        $currentItems = $Matches[2]
        if ($currentItems -notmatch "\bfamfin\b") {
            Copy-Item -Path $configPath -Destination "$configPath.famfin.bak" -Force
            $updatedItems = if ([string]::IsNullOrWhiteSpace($currentItems)) { "famfin" } else { "$($currentItems.TrimEnd()), famfin" }
            $updated = [regex]::Replace(
                $raw,
                "(?m)^(\s*whatsapp:\s*\[)([^\]]*)(\])",
                ('${1}' + $updatedItems + '${3}'),
                1
            )
            Set-Content -Path $configPath -Value $updated -NoNewline -Encoding UTF8
            Write-Host "[OK] Added 'famfin' toolset to platform_toolsets.whatsapp in config.yaml (backup: config.yaml.famfin.bak)" -ForegroundColor Green
        } else {
            Write-Host "[OK] 'famfin' toolset already present in platform_toolsets.whatsapp" -ForegroundColor DarkGreen
        }
    } else {
        Write-Host "[WARN] Could not locate 'whatsapp: [...]' under platform_toolsets in config.yaml. Add 'famfin' manually." -ForegroundColor Yellow
    }
}

# 3. Check required environment keys in Hermes .env (never prints values)
$envPath = Join-Path $HermesHome ".env"
$requiredKeys = @("FAMFIN_SUPABASE_URL", "FAMFIN_SUPABASE_SERVICE_ROLE_KEY", "FAMFIN_FAMILY_ID")
$missingKeys = @()
if (Test-Path $envPath) {
    $envLines = Get-Content -Path $envPath -ErrorAction SilentlyContinue
    foreach ($k in $requiredKeys) {
        $found = $envLines | Where-Object { $_ -match "^\s*$k=.+" }
        if (-not $found) { $missingKeys += $k }
    }
} else {
    $missingKeys = $requiredKeys
}

if ($missingKeys.Count -gt 0) {
    Write-Host "`n[ACTION NEEDED] Add these keys to '$envPath':" -ForegroundColor Yellow
    foreach ($k in $missingKeys) {
        switch ($k) {
            "FAMFIN_SUPABASE_URL"              { Write-Host "  FAMFIN_SUPABASE_URL=https://<your-project-ref>.supabase.co" }
            "FAMFIN_SUPABASE_SERVICE_ROLE_KEY" { Write-Host "  FAMFIN_SUPABASE_SERVICE_ROLE_KEY=<your-supabase-service-role-key>" }
            "FAMFIN_FAMILY_ID"                 { Write-Host "  FAMFIN_FAMILY_ID=<your-family-uuid-from-public.families>" }
        }
    }
    Write-Host "  # Optional:"
    Write-Host "  # FAMFIN_OUTBOX_POLL_SECONDS=5"
    Write-Host "  # FAMFIN_DEFAULT_MEMBER_ID=1"
    Write-Host "  # FAMFIN_TIMEZONE=Asia/Jakarta"
} else {
    Write-Host "[OK] All required FAMFIN_* keys are configured in $envPath" -ForegroundColor Green
}

# 4. Syntax-check installed Python files using Hermes bundled Python
$pyExe = Get-ChildItem -Path (Join-Path $HermesHome "tools") -Filter "python.exe" -Recurse -Depth 2 -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName

if ($pyExe) {
    $pyFiles = @(
        (Join-Path $HermesHome "plugins\famfin\__init__.py"),
        (Join-Path $HermesHome "plugins\famfin\supabase_client.py"),
        (Join-Path $HermesHome "plugins\famfin\tools.py"),
        (Join-Path $HermesHome "plugins\famfin\outbox_worker.py"),
        (Join-Path $HermesHome "hooks\famfin-outbox\handler.py")
    )
    $checkCode = @'
import ast, pathlib, sys
for p in sys.argv[1:]:
    ast.parse(pathlib.Path(p).read_text(encoding='utf-8'))
print('AST OK')
'@
    $checkCode | & $pyExe -B - @pyFiles
    if ($LASTEXITCODE -ne 0) {
        throw "Python syntax check failed!"
    }
    Write-Host "[OK] Python syntax verified with $pyExe" -ForegroundColor Green
}

Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "  1. Apply supabase/migrations/000041_whatsapp_outbox_queue.sql in Supabase Dashboard SQL Editor."
Write-Host "  2. Enable & pair WhatsApp (Baileys QR) in Hermes (Hermes Desktop -> Channels -> WhatsApp, or 'hermes gateway setup')."
Write-Host "  3. Restart Hermes Gateway so the famfin plugin & famfin-outbox hook activate."
Write-Host "  4. In your Family WhatsApp Group, ask Hermes 'berapa group id ini?' and paste it in FamFin -> Settings."
