# Run FastAPI from project root (required for "backend" package imports).
$ProjectRoot = $PSScriptRoot
Set-Location $ProjectRoot
$env:PYTHONPATH = $ProjectRoot

$port = if ($args.Count -gt 0) { $args[0] } else { "8010" }
Write-Host "Starting SkyClaim API at http://127.0.0.1:$port (project root: $ProjectRoot)"
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port $port
