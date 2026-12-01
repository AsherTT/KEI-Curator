#Requires -Version 7.0
param(
    [ValidateSet('sync', 'check', 'serve', 'migrate', 'process', 'recover')]
    [string]$Action = 'check',

    [ValidateRange(1024, 65535)]
    [int]$Port = 8000,

    [Guid]$RunId
)

$ErrorActionPreference = 'Stop'
if ($Action -in @('process', 'recover') -and
    (-not $PSBoundParameters.ContainsKey('RunId') -or $RunId -eq [Guid]::Empty)) {
    throw '执行或恢复加工时需要 -RunId。'
}
$storageRoot = 'E:\Codex存储'
$projectRoot = [System.IO.Path]::GetFullPath((Split-Path $PSScriptRoot -Parent))
if (-not $projectRoot.StartsWith($storageRoot + '\', [StringComparison]::OrdinalIgnoreCase) -and
    -not $projectRoot.StartsWith('E:\通用Agent工作区\', [StringComparison]::OrdinalIgnoreCase)) {
    throw '项目必须位于 E:\Codex存储 或 E:\通用Agent工作区 内。'
}

$backendRoot = Join-Path $projectRoot 'backend'
$cacheRoot = Join-Path $storageRoot '工具缓存\KEICurator'
$env:UV_CACHE_DIR = Join-Path $cacheRoot 'uv'
$env:TEMP = Join-Path $cacheRoot 'tmp'
$env:TMP = $env:TEMP
$env:UV_PROJECT_ENVIRONMENT = Join-Path $backendRoot '.venv'
$env:UV_PYTHON_DOWNLOADS = 'never'
$env:UV_PYTHON_PREFERENCE = 'only-system'
$env:UV_LINK_MODE = 'copy'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory -Path $env:UV_CACHE_DIR, $env:TEMP -Force | Out-Null
$environmentFile = 'E:\Codex存储\KEICurator-data\config\backend.env'
if (Test-Path -LiteralPath $environmentFile) {
    foreach ($line in Get-Content -LiteralPath $environmentFile) {
        if ([string]::IsNullOrWhiteSpace($line) -or $line.StartsWith('#')) { continue }
        $parts = $line.Split('=', 2)
        if ($parts.Count -ne 2 -or $parts[0] -notin @('KEI_DATABASE_URL', 'KEI_TEST_DATABASE_URL', 'KEI_STORAGE_ROOT')) {
            throw '本地配置包含未知字段。'
        }
        [Environment]::SetEnvironmentVariable($parts[0], $parts[1], 'Process')
    }
}

function Invoke-Uv {
    param([string[]]$Arguments)

    & uv @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "uv 执行失败，退出码：$LASTEXITCODE"
    }
}

Push-Location -LiteralPath $backendRoot
try {
    Invoke-Uv -Arguments @('sync', '--locked', '--python', '3.12')

    switch ($Action) {
        'migrate' {
            Invoke-Uv -Arguments @('run', '--locked', '--no-sync', 'alembic', 'upgrade', 'head')
        }
        'check' {
            Invoke-Uv -Arguments @('run', '--locked', '--no-sync', 'ruff', 'check', '.')
            Invoke-Uv -Arguments @('run', '--locked', '--no-sync', 'ruff', 'format', '--check', '.')
            Invoke-Uv -Arguments @('run', '--locked', '--no-sync', 'mypy')
            Invoke-Uv -Arguments @('run', '--locked', '--no-sync', 'pytest')
        }
        'serve' {
            Invoke-Uv -Arguments @(
                'run', '--locked', '--no-sync', 'uvicorn',
                'kei.bootstrap:create_app', '--factory',
                '--host', '127.0.0.1', '--port', $Port.ToString(), '--no-proxy-headers'
            )
        }
        'process' {
            Invoke-Uv -Arguments @('run', '--locked', '--no-sync', 'python', '-m', 'kei.processing.worker', 'run', $RunId.ToString())
        }
        'recover' {
            Invoke-Uv -Arguments @('run', '--locked', '--no-sync', 'python', '-m', 'kei.processing.worker', 'recover', $RunId.ToString())
        }
    }
}
finally {
    Pop-Location
}
