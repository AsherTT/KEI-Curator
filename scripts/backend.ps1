param(
    [ValidateSet('sync', 'check', 'serve')]
    [string]$Action = 'check',

    [ValidateRange(1024, 65535)]
    [int]$Port = 8000
)

$ErrorActionPreference = 'Stop'
$storageRoot = 'E:\Codex存储'
$projectRoot = [System.IO.Path]::GetFullPath((Split-Path $PSScriptRoot -Parent))
if (-not $projectRoot.StartsWith($storageRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw '请将项目放在 E:\Codex存储 内，确保运行产物遵守存储约定。'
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
                '--host', '127.0.0.1', '--port', $Port.ToString()
            )
        }
    }
}
finally {
    Pop-Location
}
