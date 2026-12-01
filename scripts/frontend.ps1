#Requires -Version 7.0
param(
    [ValidateSet('sync', 'check', 'dev', 'preview', 'browser')]
    [string]$Action = 'check',
    [ValidateRange(1024, 65535)]
    [int]$Port = 5173,
    [ValidateRange(1024, 65535)]
    [int]$BackendPort = 8000
)

$ErrorActionPreference = 'Stop'
$projectRoot = [System.IO.Path]::GetFullPath((Split-Path $PSScriptRoot -Parent))
if (-not $projectRoot.StartsWith('E:\Codex存储\', [StringComparison]::OrdinalIgnoreCase) -and
    -not $projectRoot.StartsWith('E:\通用Agent工作区\', [StringComparison]::OrdinalIgnoreCase)) {
    throw '项目必须位于 E:\Codex存储 或 E:\通用Agent工作区 内。'
}
$env:NPM_CONFIG_CACHE = 'E:\Codex存储\工具缓存\KEICurator\npm'
$env:TEMP = 'E:\Codex存储\工具缓存\KEICurator\tmp'
$env:TMP = $env:TEMP
$env:NPM_CONFIG_UPDATE_NOTIFIER = 'false'
$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = '1'
$env:KEI_API_TARGET = "http://127.0.0.1:$BackendPort"
New-Item -ItemType Directory -Force -Path $env:NPM_CONFIG_CACHE, $env:TEMP | Out-Null

function Invoke-Npm {
    param([string[]]$Arguments)
    & npm.cmd @Arguments
    if ($LASTEXITCODE -ne 0) { throw "前端操作失败，退出码：$LASTEXITCODE" }
}

Push-Location -LiteralPath (Join-Path $projectRoot 'frontend')
try {
    switch ($Action) {
        'sync' { Invoke-Npm @('ci', '--no-audit', '--no-fund') }
        'check' {
            Invoke-Npm @('run', 'lint')
            Invoke-Npm @('test')
            Invoke-Npm @('run', 'build')
        }
        'dev' { Invoke-Npm @('run', 'dev', '--', '--port', $Port.ToString()) }
        'preview' { Invoke-Npm @('run', 'preview', '--', '--port', $Port.ToString()) }
        'browser' { Invoke-Npm @('run', 'test:browser') }
    }
}
finally { Pop-Location }
