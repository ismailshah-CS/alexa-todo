<# Installs global `todo` PowerShell command and Desktop shortcut for alexa-todo. #>
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TodoPy = Join-Path $RepoDir "todo.py"
$PopupPyw = Join-Path $RepoDir "popup.pyw"

# 1. Add global `todo` function to PowerShell $PROFILE (idempotent)
$ProfileDir = Split-Path -Parent $PROFILE
if (-not (Test-Path $ProfileDir)) {
    New-Item -ItemType Directory -Force -Path $ProfileDir | Out-Null
}
if (-not (Test-Path $PROFILE)) {
    New-Item -ItemType File -Force -Path $PROFILE | Out-Null
}

$Existing = Get-Content $PROFILE -Raw -ErrorAction SilentlyContinue
$Marker = "# alexa-todo global shortcut"
if (-not $Existing -or -not $Existing.Contains($Marker)) {
    $Block = @"

$Marker
function todo {
  python "$TodoPy" @args
}
"@
    Add-Content -Path $PROFILE -Value $Block -Encoding UTF8
    Write-Host "Added 'todo' command to $PROFILE"
} else {
    Write-Host "'todo' command already present in $PROFILE"
}

# 2. Create Desktop shortcut for the popup GUI (no console window via pythonw.exe)
$PythonW = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $PythonW) {
    $PythonW = (Get-Command python.exe).Source
}
$Desktop = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $Desktop "Alexa Todo.lnk"
$Wsh = New-Object -ComObject WScript.Shell
$Sc = $Wsh.CreateShortcut($ShortcutPath)
$Sc.TargetPath = $PythonW
$Sc.Arguments = "`"$PopupPyw`""
$Sc.WorkingDirectory = $RepoDir
$Sc.Description = "Quick-add tasks and notify Amazon Echo"
$Sc.Save()
Write-Host "Created Desktop shortcut at $ShortcutPath"
