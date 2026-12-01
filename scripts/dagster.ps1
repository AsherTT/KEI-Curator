#Requires -Version 7.0
param(
    [Parameter(Mandatory)]
    [ValidateSet('sync', 'start', 'run', 'stop')]
    [string]$Action
)

$ErrorActionPreference = 'Stop'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$runtime = Join-Path $project 'backend/dagster-runtime'
$env:DAGSTER_DISABLE_TELEMETRY = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:UV_PYTHON_DOWNLOADS = 'never'
$env:UV_PYTHON_PREFERENCE = 'only-system'
$env:UV_LINK_MODE = 'copy'
$env:UV_CACHE_DIR = 'E:/Codex存储/工具缓存/KEICurator/uv'
$env:TEMP = 'E:/Codex存储/工具缓存/KEICurator/tmp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null

if ($Action -eq 'sync') {
    & uv sync --locked --project $runtime --python '3.12'
    exit $LASTEXITCODE
}

if (-not $env:DAGSTER_HOME -or -not $env:KEI_DATABASE_URL -or -not $env:KEI_STORAGE_ROOT) {
    throw '请从受保护配置显式设置 DAGSTER_HOME、KEI_DATABASE_URL 和 KEI_STORAGE_ROOT。'
}
$python = Join-Path $runtime '.venv/Scripts/python.exe'
$env:PYTHONPATH = Join-Path $project 'backend/src'
# ASCII JSON preserves Chinese path components when a hidden PowerShell uses a legacy code page.
$configured = & $python -X utf8 -B -c 'import json, os; from pathlib import Path; from kei.settings import STORAGE, is_controlled_storage_path; p=Path(os.environ["DAGSTER_HOME"]); assert p.is_absolute() and p.resolve() != STORAGE.resolve() and is_controlled_storage_path(p); print(json.dumps(str(p.resolve())))'
if ($LASTEXITCODE -ne 0) { throw 'Dagster 工作目录须位于 E:/Codex存储。' }
$env:DAGSTER_HOME = $configured | ConvertFrom-Json
New-Item -ItemType Directory -Path $env:DAGSTER_HOME -Force | Out-Null
$workspace = Join-Path $runtime 'workspace.yaml'
if ($Action -eq 'run') {
    & $python -m dagster._daemon run -w $workspace
} else {
    & $python -m dagster sensor $Action -w $workspace kei_acquisition_poll
}
exit $LASTEXITCODE
