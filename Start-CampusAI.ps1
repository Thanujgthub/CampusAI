$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$pythonPath = Join-Path $projectRoot '.venv\Scripts\python.exe'
$nextPath = Join-Path $projectRoot 'client\node_modules\next\dist\bin\next'
$clientRoot = Join-Path $projectRoot 'client'
$logRoot = Join-Path $projectRoot '.local-run'

if (!(Test-Path -LiteralPath $pythonPath)) {
    throw 'The Python environment is missing. Install backend requirements into .venv first.'
}
if (!(Test-Path -LiteralPath $nextPath)) {
    throw 'Frontend dependencies are missing. Run npm --prefix client ci first.'
}
if (!(Test-Path -LiteralPath (Join-Path $clientRoot '.next\BUILD_ID'))) {
    throw 'Build the frontend first with: npm --prefix client run build'
}
New-Item -ItemType Directory -Path $logRoot -Force | Out-Null

function Wait-CampusService([string]$Url, [string]$Name) {
    $deadline = (Get-Date).AddSeconds(45)
    do {
        try {
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5
            if ($response.StatusCode -eq 200) { return }
        } catch { }
        Start-Sleep -Milliseconds 500
    } while ((Get-Date) -lt $deadline)
    throw "$Name did not become ready. Check logs in $logRoot"
}

if (!(Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue)) {
    $backend = Start-Process -FilePath $pythonPath `
        -ArgumentList '-m uvicorn server.app.main:app --host 127.0.0.1 --port 8000' `
        -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $logRoot 'backend.log') `
        -RedirectStandardError (Join-Path $logRoot 'backend-error.log')
    Write-Host "Started backend (PID $($backend.Id))."
}
Wait-CampusService 'http://localhost:8000/api/health' 'Backend'
$health = Invoke-RestMethod 'http://localhost:8000/api/health' -TimeoutSec 10
if ($health.app_name -ne 'CampusAI' -or $health.database -ne 'connected') {
    throw 'Port 8000 is not serving a healthy CampusAI backend.'
}

if (!(Get-NetTCPConnection -State Listen -LocalPort 3000 -ErrorAction SilentlyContinue)) {
    $nodePath = (Get-Command node -ErrorAction Stop).Source
    $frontend = Start-Process -FilePath $nodePath `
        -ArgumentList "`"$nextPath`" start --hostname 127.0.0.1 --port 3000" `
        -WorkingDirectory $clientRoot -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $logRoot 'frontend.log') `
        -RedirectStandardError (Join-Path $logRoot 'frontend-error.log')
    Write-Host "Started frontend (PID $($frontend.Id))."
}
Wait-CampusService 'http://127.0.0.1:3000/login' 'Frontend'
Write-Host 'CampusAI is ready: http://127.0.0.1:3000'
Write-Host 'API documentation: http://localhost:8000/docs'
Write-Host "Logs: $logRoot"
