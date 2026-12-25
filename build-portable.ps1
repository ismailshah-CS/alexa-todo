<# Builds a self-contained AlexaTodo-Windows.zip with signed Python 3.10 embeddable runtime. #>
$ErrorActionPreference = "Stop"
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BuildRoot = Join-Path $RepoDir "build\portable"
$AppDir = Join-Path $BuildRoot "AlexaTodo"
$DistDir = Join-Path $RepoDir "dist"
$OutZip = Join-Path $DistDir "AlexaTodo-Windows.zip"
$RuntimeZip = Join-Path $BuildRoot "python-3.10.11-embed-amd64.zip"

if (Test-Path $AppDir) { Remove-Item -Recurse -Force $AppDir }
New-Item -ItemType Directory -Force -Path $AppDir, $DistDir, (Join-Path $AppDir "runtime"), (Join-Path $AppDir "ui"), (Join-Path $AppDir "assets") | Out-Null

if (-not (Test-Path $RuntimeZip)) {
    Write-Host "Downloading official signed Python 3.10.11 embeddable runtime..."
    Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.10.11/python-3.10.11-embed-amd64.zip" -OutFile $RuntimeZip
}

Expand-Archive -Force -Path $RuntimeZip -DestinationPath (Join-Path $AppDir "runtime")

# Copy only clean app files (never .env or personal todos)
Copy-Item (Join-Path $RepoDir "app.py"), (Join-Path $RepoDir "todo.py"), (Join-Path $RepoDir "Alexa Todo.vbs"), (Join-Path $RepoDir ".env.example") -Destination $AppDir
Copy-Item (Join-Path $RepoDir "ui\index.html") -Destination (Join-Path $AppDir "ui")
Copy-Item (Join-Path $RepoDir "assets\app-icon.ico"), (Join-Path $RepoDir "assets\app-icon.png") -Destination (Join-Path $AppDir "assets")

if (Test-Path $OutZip) { Remove-Item -Force $OutZip }
Compress-Archive -Path $AppDir -DestinationPath $OutZip
Write-Host "Built $OutZip ($((Get-Item $OutZip).Length) bytes)"
