# Starts the whole app on Windows with one command (Linux / Docker: scripts/dev.sh).
#   .\scripts\dev.ps1                  Redis, backend, worker, frontend, Prometheus, Grafana
#   .\scripts\dev.ps1 -NoMonitoring    without Prometheus and Grafana
#   .\scripts\dev.ps1 -Stop            stops what this script started
# Needs: backend\.env (with a reachable database), backend\venv, frontend\node_modules, Redis in WSL.
# Prometheus / Grafana are looked for in Downloads; PROMETHEUS_HOME / GRAFANA_HOME override that.
# Logs and process IDs: .dev\
param(
    [switch]$Stop,
    [switch]$NoMonitoring
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$state = Join-Path $root '.dev'
$logs = Join-Path $state 'logs'
$pidFile = Join-Path $state 'pids.json'
New-Item -ItemType Directory -Force $logs | Out-Null

# name -> @{ id; started }. The start time guards against Windows reusing a process ID.
$running = @{}
if (Test-Path $pidFile) {
    $saved = Get-Content $pidFile -Raw | ConvertFrom-Json
    foreach ($p in $saved.PSObject.Properties) {
        $proc = Get-Process -Id $p.Value.id -ErrorAction SilentlyContinue
        if ($proc -and $proc.StartTime.Ticks -eq $p.Value.started) { $running[$p.Name] = $p.Value }
    }
}

function Save-State { $running | ConvertTo-Json | Set-Content $pidFile -Encoding utf8 }

if ($Stop) {
    if ($running.ContainsKey('redis')) { & wsl.exe -e redis-cli shutdown 2>$null | Out-Null }
    foreach ($name in @($running.Keys)) {
        # /T: the whole tree (venv python and others start child processes)
        cmd /c "taskkill /PID $($running[$name].id) /T /F >nul 2>&1"
        Write-Host "stopped  $name"
        $running.Remove($name)
    }
    Save-State
    exit 0
}

function Test-Port([int]$Port) {
    # Both loopback addresses: Vite listens on IPv6 only, the others on IPv4.
    foreach ($address in '127.0.0.1', '::1') {
        $ip = [System.Net.IPAddress]::Parse($address)
        $client = New-Object System.Net.Sockets.TcpClient($ip.AddressFamily)
        try { if ($client.ConnectAsync($ip, $Port).Wait(500) -and $client.Connected) { return $true } }
        catch { }
        finally { $client.Close() }
    }
    return $false
}

function Start-DevService {
    param([string]$Name, [string]$Exe, [string[]]$Arguments, [string]$Directory, [int]$Port = 0, [int]$WaitSeconds = 60)
    if ($running.ContainsKey($Name)) { Write-Host "running  $Name (already started)"; return }
    if ($Port -and (Test-Port $Port)) { Write-Host "skipped  $Name (port $Port is already in use)"; return }

    $out = Join-Path $logs "$Name.log"
    $err = Join-Path $logs "$Name.err.log"
    $proc = Start-Process -FilePath $Exe -ArgumentList $Arguments -WorkingDirectory $Directory -WindowStyle Hidden `
        -RedirectStandardOutput $out -RedirectStandardError $err -PassThru
    $running[$Name] = @{ id = $proc.Id; started = $proc.StartTime.Ticks }
    Save-State

    # Ready when the port answers; a service with no port must simply still be alive after a few seconds.
    $deadline = (Get-Date).AddSeconds($(if ($Port) { $WaitSeconds } else { 5 }))
    while ((Get-Date) -lt $deadline -and -not $proc.HasExited) {
        if ($Port -and (Test-Port $Port)) { break }
        Start-Sleep -Milliseconds 500
    }
    if ($proc.HasExited -or ($Port -and -not (Test-Port $Port))) {
        Write-Host "FAILED   $Name  (log: $err)" -ForegroundColor Red
        Get-Content $err, $out -Tail 15 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "         $_" }
        if ($proc.HasExited) { $running.Remove($Name); Save-State }
        $script:failed = $true
        return
    }
    Write-Host "started  $Name"
}

# Check everything first, so a missing piece is reported before anything starts.
$python = Join-Path $root 'backend\venv\Scripts\python.exe'
$vite = Join-Path $root 'frontend\node_modules\vite\bin\vite.js'
$missing = @()
if (-not (Test-Path (Join-Path $root 'backend\.env'))) { $missing += 'backend\.env (copy backend\.env.example)' }
if (-not (Test-Path $python)) { $missing += 'backend\venv (python -m venv venv, then pip install -r requirements.txt)' }
if (-not (Test-Path $vite)) { $missing += 'frontend\node_modules (npm ci in frontend)' }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { $missing += 'Node.js' }
if (-not (Test-Port 6379)) {
    $found = if (Get-Command wsl.exe -ErrorAction SilentlyContinue) { & wsl.exe -e sh -c 'command -v redis-server' }
    if (-not $found) { $missing += 'Redis (in WSL: sudo apt install redis-server)' }
}
if (-not $NoMonitoring) {
    $downloads = Join-Path $env:USERPROFILE 'Downloads'
    $prometheus = if ($env:PROMETHEUS_HOME) { Join-Path $env:PROMETHEUS_HOME 'prometheus.exe' } else {
        Get-ChildItem "$downloads\prometheus-*\prometheus.exe", "$downloads\prometheus-*\*\prometheus.exe" -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
    }
    $grafanaHome = if ($env:GRAFANA_HOME) { $env:GRAFANA_HOME } else {
        Get-ChildItem "$downloads\grafana\grafana-*" -Directory -ErrorAction SilentlyContinue |
            Sort-Object Name -Descending | Select-Object -First 1 -ExpandProperty FullName
    }
    if (-not ($prometheus -and (Test-Path $prometheus))) { $missing += 'Prometheus (set PROMETHEUS_HOME, or use -NoMonitoring)' }
    if (-not ($grafanaHome -and (Test-Path "$grafanaHome\bin\grafana.exe"))) { $missing += 'Grafana (set GRAFANA_HOME, or use -NoMonitoring)' }
}
if ($missing) {
    Write-Host 'Missing:' -ForegroundColor Red
    $missing | ForEach-Object { Write-Host "  - $_" }
    exit 1
}

$env:PYTHONUNBUFFERED = '1'
$env:PYTHONIOENCODING = 'utf-8'    # redirected output would otherwise fail on Hindi text
$backend = Join-Path $root 'backend'
$script:failed = $false

Start-DevService -Name redis -Exe wsl.exe -Arguments '-e', 'redis-server', '--dir', '/tmp' -Directory $root -Port 6379
# No --reload: a reload resets the metric totals.
Start-DevService -Name backend -Exe $python -Arguments '-m', 'uvicorn', 'main:app', '--port', '8000' -Directory $backend `
    -Port 8000 -WaitSeconds 120
Start-DevService -Name worker -Exe $python -Arguments 'worker.py' -Directory $backend
Start-DevService -Name frontend -Exe node -Arguments "`"$vite`"", '--port', '5173', '--strictPort' `
    -Directory (Join-Path $root 'frontend') -Port 5173

if (-not $NoMonitoring) {
    Start-DevService -Name prometheus -Exe $prometheus -Directory $root -Port 9090 -Arguments `
        "--config.file=`"$root\monitoring\prometheus.yml`"", "--storage.tsdb.path=`"$state\prometheus-data`"",
        '--web.listen-address=127.0.0.1:9090'
    $env:GF_PATHS_PROVISIONING = Join-Path $root 'monitoring\grafana'
    $env:VOYAGEAI_DASHBOARDS = Join-Path $root 'docs\grafana'
    $env:GF_SERVER_HTTP_ADDR = '127.0.0.1'
    Start-DevService -Name grafana -Exe "$grafanaHome\bin\grafana.exe" -Directory $grafanaHome -Port 3000 `
        -Arguments 'server', '--homepath', "`"$grafanaHome`""
}

Write-Host ''
Write-Host 'App        http://localhost:5173'
if (-not $NoMonitoring) { Write-Host 'Dashboard  http://localhost:3000/d/voyageai-backend' }
Write-Host "Logs       $logs"
Write-Host 'Stop       ./dev stop  (PowerShell: .\scripts\dev.ps1 -Stop)'
if ($script:failed) { exit 1 }
