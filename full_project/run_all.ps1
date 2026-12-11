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

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Paths = Get-Content -Raw -LiteralPath (Join-Path $ProjectRoot "data_paths.json") | ConvertFrom-Json
$DataRoot = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($ProjectRoot, $Paths.data_root))
$ImageRoot = Join-Path (Join-Path $DataRoot $Paths.images) "project_files"
$TrainingRuns = Join-Path $ImageRoot "full_project\runs\training"
$EvaluationRuns = Join-Path $ImageRoot "full_project\runs\yolo_eval"
$RunDirectory = Join-Path $TrainingRuns $RunName
if (Test-Path -LiteralPath $RunDirectory) {
    throw "The training run already exists: $RunDirectory. Choose a different RunName."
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
    "--project", $TrainingRuns,
    "--name", $RunName,
    "--test-after"
)

$Weights = Join-Path $RunDirectory "weights\best.pt"
if (-not (Test-Path -LiteralPath $Weights)) {
    throw "Training finished without the expected checkpoint: $Weights"
}

Write-Host "4/5 Evaluating the selected checkpoint on the held-out test split..."
Invoke-ProjectPython @(
    "scripts\test_yolo_model.py",
    "--weights", $Weights,
    "--device", "0",
    "--project", $EvaluationRuns,
    "--name", ($RunName + "_test")
)

$ConfigPath = Join-Path $PSScriptRoot "configs\application_model.json"
$Config = [ordered]@{
    version = $RunName
    weights_data = "full_project/runs/training/$RunName/weights/best.pt"
    status = "Selected after training and held-out test evaluation."
}
$Config | ConvertTo-Json | Set-Content -LiteralPath $ConfigPath -Encoding utf8

Write-Host "5/5 Starting the web interface..."
Write-Host "Open http://127.0.0.1:8765 in your browser. Press Ctrl+C here to stop it."
Invoke-ProjectPython @("model_web_app.py", "--weights", $Weights, "--device", "0")
