[CmdletBinding()]
param(
    [string]$UserDir = (Join-Path $env:APPDATA 'Rime'),
    [switch]$Update,
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$UserDir = [IO.Path]::GetFullPath($UserDir)
if (-not (Test-Path -LiteralPath $UserDir -PathType Container)) {
    throw 'Rime user folder not found. Install Weasel first, or provide -UserDir.'
}
$expected = '2a5a2b7c77f8f3d7c0836dfc8fd8b791ac2574d8bd93a3a2baaae1ee4861f5be'
$dbTarget = Join-Path $UserDir 'predict-cangnext.db'
$files = @('cangnext.schema.yaml', 'lua/cangnext_ascii_guard.lua',
    'lua/cangnext_cangjie3_aliases.lua', 'lua/cangnext_cangjie3_translator.lua',
    'lua/cangnext_hk_frequency.lua', 'lua/cangnext_rank.lua',
    'lua/cangnext_code_guard.lua', 'lua/cangnext_valid_prefixes.lua',
    'lua/cangnext-beep-x64.dll')
$copy = @()
foreach ($rel in $files) {
    $source = Join-Path (Join-Path $root 'rime') $rel
    $dest = Join-Path $UserDir $rel
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Missing package file: $rel" }
    if (Test-Path -LiteralPath $dest) {
        if ((Get-FileHash -LiteralPath $source).Hash -eq (Get-FileHash -LiteralPath $dest).Hash) { continue }
        if (-not $Update) { throw "Existing CangNext file differs: $rel. Use -Update after backing up." }
    }
    $copy += @{Source=$source; Dest=$dest; Relative=$rel}
}
$download = $true
if (Test-Path -LiteralPath $dbTarget) {
    if ((Get-FileHash -LiteralPath $dbTarget).Hash -eq $expected) { $download = $false }
    elseif (-not $Update) { throw 'Existing CangNext prediction DB differs. Back it up and use -Update.' }
}
Write-Host "CangNext v0.7.0 -> $UserDir"
if ($DryRun) {
    foreach ($item in $copy) { Write-Host "Would copy $($item.Relative)" }
    if ($download) { Write-Host 'Would download and validate the public prediction database.' }
    return
}
$tempDb = $null
try {
    if ($download) {
        $tempDb = [IO.Path]::GetTempFileName()
        Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/rime/librime-predict/releases/download/data-1.0/predict.db' -OutFile $tempDb
        if ((Get-FileHash -LiteralPath $tempDb).Hash -ne $expected) { throw 'Prediction database SHA-256 verification failed; no files installed.' }
    }
    if ($copy.Count -gt 0) { New-Item -ItemType Directory -Path (Join-Path $UserDir 'lua') -Force | Out-Null }
    foreach ($item in $copy) { Copy-Item -LiteralPath $item.Source -Destination $item.Dest -Force }
    if ($download) { Copy-Item -LiteralPath $tempDb -Destination $dbTarget -Force }
} finally {
    if ($tempDb -and (Test-Path -LiteralPath $tempDb)) { Remove-Item -LiteralPath $tempDb -Force }
}
Write-Host 'Done. Open Weasel input settings, enable CangNext and redeploy.' -ForegroundColor Green
Write-Host 'Other schemas, custom settings and personal dictionaries were not modified.'
