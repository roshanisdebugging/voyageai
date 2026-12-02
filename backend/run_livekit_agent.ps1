# Start the LiveKit agent worker (backend/livekit_voice/agent.py) with its own venv, in dev mode.
# Usage (from backend/):
#   .\run_livekit_agent.ps1                               # normal
#   $env:VOICE_DEBUG_WAV = "1"; .\run_livekit_agent.ps1   # also save each utterance as a WAV
# Extra arguments replace "dev", e.g. .\run_livekit_agent.ps1 start

$python = Join-Path $PSScriptRoot "livekit_voice\.venv\Scripts\python.exe"
$agent  = Join-Path $PSScriptRoot "livekit_voice\agent.py"

if (-not (Test-Path $python)) {
    Write-Error "Agent venv missing. Create it once: cd livekit_voice; python -m venv .venv; .venv\Scripts\pip install -r requirements-agent.txt"
    exit 1
}

[string[]]$mode = if ($args.Count -gt 0) { $args } else { "dev" }  # always an array, so @mode splats words
& $python $agent @mode
exit $LASTEXITCODE
