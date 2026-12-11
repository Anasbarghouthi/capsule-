param(
    [string]$RunName = ("polyp_yolo26s_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
Set-Location -LiteralPath $PSScriptRoot

$Python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $Python)) {
    throw "Project Python was not found at $Python"
}

function Invoke-ProjectPython {
    param([string[]]$CommandArguments)
    & $Python @CommandArguments
    if ($LASTEXITCODE -ne 0) {
        throw "Python command failed with exit code $LASTEXITCODE"
    }
}

Write-Host "1/5 Checking the dataset and environment..."
Invoke-ProjectPython @("scripts\check_training_readiness.py")

Write-Host "2/5 Running preparation regression tests..."
Invoke-ProjectPython @("scripts\test_preparation.py")

Write-Host "3/5 Training run: $RunName"
Invoke-ProjectPython @(
    "scripts\train_yolo_model.py",
    "--project", "runs\training",
    "--name", $RunName,
    "--test-after"
)

$Weights = Join-Path $PSScriptRoot "runs\training\$RunName\weights\best.pt"
if (-not (Test-Path -LiteralPath $Weights)) {
    throw "Training finished without the expected checkpoint: $Weights"
}

Write-Host "4/5 Evaluating the selected checkpoint on the held-out test split..."
Invoke-ProjectPython @(
    "scripts\test_yolo_model.py",
    "--weights", $Weights,
    "--data", "datasets\polyp_v3\data.yaml",
    "--device", "0",
    "--project", "runs\yolo_eval",
    "--name", ($RunName + "_test")
)

$ConfigPath = Join-Path $PSScriptRoot "configs\application_model.json"
$Config = [ordered]@{
    version = $RunName
    weights = "runs/training/$RunName/weights/best.pt"
    status = "Selected after training and held-out test evaluation."
}
$Config | ConvertTo-Json | Set-Content -LiteralPath $ConfigPath -Encoding utf8

Write-Host "5/5 Starting the web interface..."
Write-Host "Open http://127.0.0.1:8765 in your browser. Press Ctrl+C here to stop it."
Invoke-ProjectPython @("model_web_app.py", "--weights", $Weights, "--device", "0")
