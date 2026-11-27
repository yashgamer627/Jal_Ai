$ErrorActionPreference='Stop'; $root=Split-Path -Parent $PSScriptRoot; Set-Location $root
if (-not (Test-Path 'ml-service/.venv/Scripts/python.exe')) { throw 'Run .\scripts\setup.ps1 first.' }
Set-Location ml-service
& ./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
