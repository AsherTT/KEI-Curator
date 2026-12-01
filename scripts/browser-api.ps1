#Requires -Version 7.0
param(
    [switch]$ResetTestDatabase,
    [ValidateRange(1024, 65535)]
    [int]$Port = 8012
)

$ErrorActionPreference = 'Stop'
$projectRoot = [System.IO.Path]::GetFullPath((Split-Path $PSScriptRoot -Parent))
if (-not $projectRoot.StartsWith('E:\Codex存储\', [StringComparison]::OrdinalIgnoreCase) -and
    -not $projectRoot.StartsWith('E:\通用Agent工作区\', [StringComparison]::OrdinalIgnoreCase)) {
    throw '项目必须位于 E:\Codex存储 或 E:\通用Agent工作区 内。'
}
$env:TEMP = 'E:\Codex存储\工具缓存\KEICurator\tmp'
$env:TMP = $env:TEMP
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
$arguments = @('-B', (Join-Path $projectRoot 'frontend/tests/serve_api.py'), '--port', $Port.ToString())
if ($ResetTestDatabase) { $arguments += '--reset-test-database' }
Push-Location -LiteralPath $projectRoot
try {
    & (Join-Path $projectRoot 'backend/.venv/Scripts/python.exe') @arguments
    if ($LASTEXITCODE -ne 0) { throw '浏览器测试 API 启动或执行失败。' }
}
finally { Pop-Location }
