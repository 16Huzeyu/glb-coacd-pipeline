# 本地执行与 CI workflow 相同的处理流程
# 用法: .\scripts\run_local.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "==> Install dependencies"
pip install -r scripts/requirements.txt

Write-Host "==> Run unit tests"
pytest tests/ -v

Write-Host "==> Process GLBs"
python scripts/process_models.py `
  --filelist filelist.txt `
  --work-dir output `
  --cache-dir .cache/glb `
  --threshold 0.05

Write-Host "==> Verify CoACD outputs"
$hulls = Get-ChildItem -Path "output\*\coacd_hulls\hull_*.obj" -ErrorAction SilentlyContinue
if (-not $hulls -or $hulls.Count -eq 0) {
    Write-Error "No CoACD hull OBJ files found under output\*\coacd_hulls\"
}
Write-Host "Found $($hulls.Count) CoACD hull file(s)"

$artifactDir = Join-Path $Root "coacd-results-local"
if (Test-Path $artifactDir) { Remove-Item -Recurse -Force $artifactDir }
New-Item -ItemType Directory -Path $artifactDir | Out-Null

Get-ChildItem -Path "output\*\coacd_hulls" -Directory | ForEach-Object {
    $modelName = $_.Parent.Name
    $dest = Join-Path $artifactDir $modelName
    Copy-Item -Path $_.FullName -Destination (Join-Path $dest "coacd_hulls") -Recurse
}

Write-Host "==> Done. CoACD results copied to: $artifactDir"
