<# Installs global `todo` command (CMD + PowerShell) and Desktop shortcut for alexa-todo. #>
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TodoPy = Join-Path $RepoDir "todo.py"
$PopupPyw = Join-Path $RepoDir "popup.pyw"
$IconIco = Join-Path $RepoDir "assets\app-icon.ico"

$PythonExe = (Get-Command python.exe).Source
$PythonW = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $PythonW) { $PythonW = $PythonExe }

# 1. Install todo.cmd into Python's Scripts folder (on user PATH -> works in CMD, PowerShell, Win+R)
$ScriptsDir = Join-Path (Split-Path -Parent $PythonExe) "Scripts"
if (Test-Path $ScriptsDir) {
    $CmdShim = Join-Path $ScriptsDir "todo.cmd"
    "@echo off`r`n`"$PythonExe`" `"$TodoPy`" %*`r`n" | Set-Content -Path $CmdShim -Encoding ASCII
    Write-Host "Installed global command shim at $CmdShim"
}

# 2. Also add `todo` function to PowerShell $PROFILE (idempotent)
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
}

# 3. Create Desktop shortcut on both known Desktop paths (OneDrive + local Desktop)
$DesktopPaths = @(
    [Environment]::GetFolderPath("Desktop"),
    (Join-Path $env:USERPROFILE "Desktop")
) | Select-Object -Unique

$Wsh = New-Object -ComObject WScript.Shell
foreach ($Desktop in $DesktopPaths) {
    if (Test-Path $Desktop) {
        $ShortcutPath = Join-Path $Desktop "Alexa Todo.lnk"
        $Sc = $Wsh.CreateShortcut($ShortcutPath)
        $Sc.TargetPath = $PythonW
        $Sc.Arguments = "`"$PopupPyw`""
        $Sc.WorkingDirectory = $RepoDir
        if (Test-Path $IconIco) { $Sc.IconLocation = $IconIco }
        $Sc.Description = "Quick-add tasks and notify Amazon Echo"
        $Sc.Save()
        Write-Host "Created Desktop shortcut at $ShortcutPath"
    }
}

# 4. Register background Windows scheduled task (every 1 minute) for missed-task reminders
$TaskName = "AlexaTodoReminder"
$TaskCmd = "`"$PythonW`" `"$TodoPy`" check-due"
schtasks /Create /F /SC MINUTE /MO 1 /TN $TaskName /TR $TaskCmd | Out-Null
if ($LASTEXITCODE -eq 0) {
    Write-Host "Registered background reminder check ($TaskName, every 1 min)"
} else {
    Write-Host "Note: Could not register background reminder task (you can still run 'todo check-due')."
}
