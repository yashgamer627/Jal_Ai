$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw 'Install Python 3.11 and make the py launcher available.' }
py -3.11 -m venv ml-service/.venv
& ml-service/.venv/Scripts/python.exe -m pip install --upgrade pip
& ml-service/.venv/Scripts/python.exe -m pip install -r ml-service/requirements.txt
& ml-service/.venv/Scripts/python.exe ml-service/training/generate_dataset.py
Push-Location ml-service/training
& ../.venv/Scripts/python.exe train_all.py
Pop-Location
Write-Host 'Python setup and model training complete. Configure MySQL credentials via environment variables before starting Java.'
