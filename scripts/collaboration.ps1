param(
    [ValidateSet('context', 'check', 'render', 'update', 'schema')]
    [string]$Action = 'context',
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$Remaining
)
$ErrorActionPreference = 'Stop'
$collaborationRoot = Split-Path $PSScriptRoot -Parent
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:TEMP = Join-Path $collaborationRoot '.tmp'
$env:TMP = $env:TEMP
& (Join-Path $collaborationRoot 'backend/.venv/Scripts/python.exe') -X utf8 -B (Join-Path $PSScriptRoot 'collaboration/runtime.py') $Action @Remaining
exit $LASTEXITCODE
