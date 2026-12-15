$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    $python = "python"
}
$env:PYTHONPATH = Join-Path $projectRoot "src"
Set-Location $projectRoot

function Invoke-Checked {
    param([string[]]$Arguments)
    & $python @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code ${LASTEXITCODE}: $python $($Arguments -join ' ')"
    }
}

Invoke-Checked @('scripts/make_synthetic_dataset.py')
Invoke-Checked @('scripts/audit_dataset.py', '--config', 'configs/smoke.yaml')
Invoke-Checked @('scripts/create_splits.py', '--config', 'configs/smoke.yaml')
foreach ($model in @('metadata', 'image', 'multimodal')) {
    Invoke-Checked @('scripts/train_model.py', '--config', 'configs/smoke.yaml', '--model', $model)
    Invoke-Checked @('scripts/evaluate_model.py', '--config', 'configs/smoke.yaml', '--model', $model)
}

Write-Host "Synthetic smoke test completed successfully."
