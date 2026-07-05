# Start the Pathfinder AI web app locally on Windows (PowerShell).
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

# Load .env if present
if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]*)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim().Trim('"')
            [System.Environment]::SetEnvironmentVariable($name, $value)
        }
    }
}

if (-not $env:PORT) { $env:PORT = "8000" }
Write-Host "Starting Pathfinder AI on http://localhost:$($env:PORT)"
uv run python ui/app.py
