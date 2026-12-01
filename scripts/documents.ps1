#Requires -Version 7.0
param(
    [ValidateSet('sync', 'prepare', 'check')]
    [string]$Action = 'check'
)

$ErrorActionPreference = 'Stop'
$projectRoot = [IO.Path]::GetFullPath((Split-Path $PSScriptRoot -Parent))
if (-not $projectRoot.StartsWith('E:\Codex存储\', [StringComparison]::OrdinalIgnoreCase) -and
    -not $projectRoot.StartsWith('E:\通用Agent工作区\', [StringComparison]::OrdinalIgnoreCase)) {
    throw '项目必须位于 E:\Codex存储 或 E:\通用Agent工作区 内。'
}
$runtimeRoot = Join-Path $projectRoot 'backend/document-runtime'
$env:UV_CACHE_DIR = 'E:/Codex存储/工具缓存/KEICurator/uv'
$env:TEMP = 'E:/Codex存储/工具缓存/KEICurator/tmp'
$env:TMP = $env:TEMP
$env:UV_PYTHON_DOWNLOADS = 'never'
$env:UV_PYTHON_PREFERENCE = 'only-system'
$env:UV_LINK_MODE = 'copy'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory -Force $env:TEMP, $env:UV_CACHE_DIR | Out-Null

if ($Action -eq 'sync') {
    # The API environment remains separate; only this action installs parser dependencies.
    $env:UV_PROJECT_ENVIRONMENT = Join-Path $runtimeRoot '.venv'
    & uv sync --locked --python 3.12 --project $runtimeRoot
    if ($LASTEXITCODE -ne 0) { throw '文档环境准备失败。' }
} elseif ($Action -eq 'prepare') {
    $python = Join-Path $runtimeRoot '.venv/Scripts/python.exe'
    & $python (Join-Path $runtimeRoot 'prepare_models.py')
    if ($LASTEXITCODE -ne 0) { throw '固定模型准备失败。' }
    & $python (Join-Path $runtimeRoot 'create_samples.py')
    if ($LASTEXITCODE -ne 0) { throw '原创样本准备失败。' }
} else {
    $python = Join-Path $projectRoot 'backend/.venv/Scripts/python.exe'
    $env:PYTHONPATH = Join-Path $projectRoot 'backend/src'
    & $python (Join-Path $runtimeRoot 'verify_samples.py')
    if ($LASTEXITCODE -ne 0) { throw '真实文档样本核对失败。' }
    $config = 'E:/Codex存储/KEICurator-data/config/backend.env'
    foreach ($line in Get-Content -LiteralPath $config) {
        if ($line.StartsWith('KEI_TEST_DATABASE_URL=')) {
            $env:KEI_TEST_DATABASE_URL = $line.Split('=', 2)[1]
        }
    }
    & $python (Join-Path $runtimeRoot 'verify_pipeline.py')
    if ($LASTEXITCODE -ne 0) { throw '真实文档加工链路核对失败。' }
}
