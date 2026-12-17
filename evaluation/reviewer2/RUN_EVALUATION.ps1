$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $RepoRoot
python (Join-Path $PSScriptRoot "run_all.py")
if ($LASTEXITCODE -ne 0) { throw "Reviewer 2 evaluation failed with exit code $LASTEXITCODE" }
