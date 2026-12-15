$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv-gpu\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) { throw "GPU environment not found: $python" }
$env:PYTHONPATH = Join-Path $projectRoot "src"
$env:PYTORCH_CUDA_ALLOC_CONF = "expandable_segments:True"
Set-Location $projectRoot

function Invoke-Checked {
    param([string[]]$Arguments)
    & $python @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code ${LASTEXITCODE}: $python $($Arguments -join ' ')"
    }
}

foreach ($model in @('metadata', 'image', 'multimodal')) {
    $batchSize = if ($model -eq 'metadata') { '32' } else { '8' }
    Invoke-Checked @('scripts/train_model.py', '--config', 'configs/default.yaml', '--model', $model, '--run-tag', 'gpu', '--batch-size', $batchSize, '--amp')
    $checkpoint = "artifacts/checkpoints/best_${model}_gpu.pt"
    Invoke-Checked @('scripts/evaluate_model.py', '--config', 'configs/default.yaml', '--model', $model, '--checkpoint', $checkpoint)
}

Write-Host "GPU experiments completed successfully."
