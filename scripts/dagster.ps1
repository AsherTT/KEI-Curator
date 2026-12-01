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
$env:UV_CACHE_DIR = Join-Path $project '.cache/dagster-uv'
$env:TEMP = Join-Path $project '.tmp/dagster-temp'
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
# ASCII JSON preserves Chinese path components when a hidden PowerShell uses a legacy code page.
$configured = & $python -X utf8 -B -c 'import json, os; from pathlib import Path; p=Path(os.environ["DAGSTER_HOME"]); root=Path("E:/Codex存储").resolve(); assert p.is_absolute() and p.resolve() != root and p.resolve().is_relative_to(root); print(json.dumps(str(p.resolve())))'
if ($LASTEXITCODE -ne 0) { throw 'Dagster 工作目录须位于 E:/Codex存储。' }
$env:DAGSTER_HOME = $configured | ConvertFrom-Json
New-Item -ItemType Directory -Path $env:DAGSTER_HOME -Force | Out-Null
$workspace = Join-Path $runtime 'workspace.yaml'
if ($Action -eq 'run') {
    & (Join-Path $runtime '.venv/Scripts/dagster-daemon.exe') run -w $workspace
} else {
    & (Join-Path $runtime '.venv/Scripts/dagster.exe') sensor $Action -w $workspace kei_acquisition_poll
}
exit $LASTEXITCODE
