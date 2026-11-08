#Requires -Version 7.0
param(
    [ValidateSet('init', 'start', 'stop', 'status')]
    [string]$Action = 'status'
)

$ErrorActionPreference = 'Stop'
$bin = 'E:\Codex存储\runtimes\pg18\pgsql\bin'
$root = 'E:\Codex存储\KEICurator-data'
$data = Join-Path $root 'postgres'
$config = Join-Path $root 'config'
$environmentFile = Join-Path $config 'backend.env'
$adminPasswordFile = Join-Path $config 'postgres-admin-password'
$port = 55432
$env:TEMP = 'E:\Codex存储\工具缓存\KEICurator\tmp'
$env:TMP = $env:TEMP
if (-not (Test-Path -LiteralPath (Join-Path $bin 'pg_ctl.exe'))) {
    throw '未找到 E 盘 PostgreSQL 18.6 二进制，请按 backend/README.md 准备。'
}
$filesystem = New-Object -ComObject Scripting.FileSystemObject
$bin = $filesystem.GetFolder($bin).ShortPath
if ($bin -match '[^\x00-\x7F]') { throw 'PostgreSQL 运行路径需要可用的 ASCII 短路径。' }

function Invoke-Pg {
    param([string]$Program, [string[]]$Arguments)
    & (Join-Path $bin $Program) @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program 执行失败：$LASTEXITCODE" }
}

function Start-Database {
    $nativeData = $filesystem.GetFolder($data).ShortPath
    $nativeRoot = $filesystem.GetFolder($root).ShortPath
    if ($nativeData -match '[^\x00-\x7F]' -or $nativeRoot -match '[^\x00-\x7F]') {
        throw 'PostgreSQL 数据与日志目录需要可用的 ASCII 短路径。'
    }
    & (Join-Path $bin 'pg_ctl.exe') -D $nativeData status *> $null
    if ($LASTEXITCODE -ne 0) {
        $process = Start-Process -FilePath (Join-Path $bin 'pg_ctl.exe') -ArgumentList @(
            '-D', $nativeData, '-l', (Join-Path $nativeRoot 'postgres.log'),
            '-o', "`"-h 127.0.0.1 -p $port`"", '-w', 'start'
        ) -WindowStyle Hidden -PassThru
        $process.WaitForExit()
        if ($process.ExitCode -ne 0) { throw '启动 PostgreSQL 失败，请检查 E 盘 postgres.log。' }
        & (Join-Path $bin 'pg_ctl.exe') -D $nativeData status *> $null
        if ($LASTEXITCODE -ne 0) { throw '启动后的 PostgreSQL 未运行。' }
        Write-Output '本机 PostgreSQL 已启动。'
    }
}

if ($Action -eq 'init') {
    if ((Test-Path -LiteralPath (Join-Path $data 'PG_VERSION')) -and
        -not (Test-Path -LiteralPath $environmentFile)) {
        throw '已有数据库但缺少 backend.env，请恢复原配置；不会生成新密码或修改现有角色。'
    }
    New-Item -ItemType Directory -Path $data, $config, $env:TEMP -Force | Out-Null
    $principal = [Security.Principal.WindowsIdentity]::GetCurrent().Name
    & icacls $data /grant "${principal}:(OI)(CI)F" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw '数据库目录权限配置失败。' }
    & icacls $config /inheritance:r /grant:r "${principal}:(OI)(CI)F" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw '凭据目录权限配置失败。' }

    if (-not (Test-Path -LiteralPath (Join-Path $data 'PG_VERSION'))) {
        if (Test-Path -LiteralPath $adminPasswordFile) {
            $adminPassword = (Get-Content -LiteralPath $adminPasswordFile -Raw).Trim()
        }
        else {
            $adminPassword = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(24)).ToLowerInvariant()
            Set-Content -LiteralPath $adminPasswordFile -Value $adminPassword -Encoding ascii
        }
        $nativeData = $filesystem.GetFolder($data).ShortPath
        $nativePassword = $filesystem.GetFile($adminPasswordFile).ShortPath
        Invoke-Pg 'initdb.exe' @('-D', $nativeData, '-U', 'kei_admin', '--auth=scram-sha-256', '--encoding=UTF8', '--locale=C', '--pwfile', $nativePassword)
    }
    if (-not (Test-Path -LiteralPath $adminPasswordFile)) { throw '缺少现有数据库的管理凭据，保持现有数据库不变。' }
    if (-not (Test-Path -LiteralPath $environmentFile)) {
        $appPassword = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(24)).ToLowerInvariant()
        @(
            "KEI_DATABASE_URL=postgresql+psycopg://kei_app:${appPassword}@127.0.0.1:${port}/kei_curator"
            "KEI_TEST_DATABASE_URL=postgresql+psycopg://kei_app:${appPassword}@127.0.0.1:${port}/kei_curator_test"
            'KEI_STORAGE_ROOT=E:\Codex存储\KEICurator-data\objects'
        ) | Set-Content -LiteralPath $environmentFile -Encoding utf8NoBOM
    }
    else {
        $urlLine = Get-Content -LiteralPath $environmentFile | Where-Object { $_.StartsWith('KEI_DATABASE_URL=') }
        $appPassword = ([Uri]($urlLine.Substring('KEI_DATABASE_URL='.Length).Replace('postgresql+psycopg://', 'postgresql://'))).UserInfo.Split(':', 2)[1]
    }
    Start-Database
    $previousPassword = $env:PGPASSWORD
    try {
        $env:PGPASSWORD = (Get-Content -LiteralPath $adminPasswordFile -Raw).Trim()
        $psql = Join-Path $bin 'psql.exe'
        $common = @('-X', '-w', '-h', '127.0.0.1', '-p', $port.ToString(), '-U', 'kei_admin', '-d', 'postgres', '-v', 'ON_ERROR_STOP=1')
        $roleExists = & $psql @common -Atc "SELECT count(*) FROM pg_roles WHERE rolname='kei_app'"
        if ($LASTEXITCODE -ne 0) { throw '无法连接本地管理数据库。' }
        if ($roleExists -eq '0') {
            "CREATE ROLE kei_app LOGIN NOSUPERUSER NOCREATEDB PASSWORD '$appPassword';" | & $psql @common
            if ($LASTEXITCODE -ne 0) { throw '创建应用角色失败。' }
        }
        foreach ($database in @('kei_curator', 'kei_curator_test')) {
            $exists = & $psql @common -Atc "SELECT count(*) FROM pg_database WHERE datname='$database'"
            if ($LASTEXITCODE -ne 0) { throw '查询数据库失败。' }
            if ($exists -eq '0') { Invoke-Pg 'psql.exe' ($common + @('-c', "CREATE DATABASE $database OWNER kei_app")) }
        }
    }
    finally { $env:PGPASSWORD = $previousPassword }
    Write-Output '本地开发数据库和独立测试库已准备；凭据仅保存在 E 盘配置目录。'
}
elseif ($Action -eq 'start') { Start-Database }
elseif ($Action -eq 'stop') { Invoke-Pg 'pg_ctl.exe' @('-D', $filesystem.GetFolder($data).ShortPath, '-m', 'fast', '-w', 'stop') }
else { Invoke-Pg 'pg_ctl.exe' @('-D', $filesystem.GetFolder($data).ShortPath, 'status') }
