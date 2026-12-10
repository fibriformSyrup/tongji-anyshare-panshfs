$root = $PSScriptRoot
$python = (Get-Command python.exe).Source
$pythonw = Join-Path (Split-Path $python) 'pythonw.exe'
if (-not (Test-Path $pythonw)) { $pythonw = $python }
$script = Join-Path $root 'panshfs_tray.py'

$ws = New-Object -ComObject WScript.Shell
$p = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Startup\PanshFS.lnk'
$s = $ws.CreateShortcut($p)
$s.TargetPath = $pythonw
$s.Arguments = '"' + $script + '"'
$s.WorkingDirectory = $root
$s.Description = 'PanshFS tray (P:)'
$s.Save()
Test-Path $p
