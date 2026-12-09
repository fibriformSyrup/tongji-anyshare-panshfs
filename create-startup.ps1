$ws = New-Object -ComObject WScript.Shell
$p = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Startup\PanshFS.lnk'
$s = $ws.CreateShortcut($p)
$s.TargetPath = 'C:\Users\Ryan_Hu\AppData\Local\Programs\Python\Python311\pythonw.exe'
$s.Arguments = '"C:\Users\Ryan_Hu\panshfs\panshfs_tray.py"'
$s.WorkingDirectory = 'C:\Users\Ryan_Hu\panshfs'
$s.Description = 'PanshFS tray (P:)'
$s.Save()
Test-Path $p
