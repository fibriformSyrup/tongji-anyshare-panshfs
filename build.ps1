param(
    [switch]$SkipPyInstaller
)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location $root

$py = Join-Path $root ".venv-build\Scripts\python.exe"
if (-not (Test-Path $py)) {
    python -m venv .venv-build
    & $py -m pip install -U pip -q -i https://pypi.tuna.tsinghua.edu.cn/simple
}
& $py -m pip install -q -r requirements.txt pyinstaller==6.3.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

if (-not $SkipPyInstaller) {
    & $py -m PyInstaller --clean --noconfirm PanshFS.spec
}

$vendor = Join-Path $root "vendor"
New-Item -ItemType Directory -Force $vendor | Out-Null
$msi = Join-Path $vendor "winfsp-2.2.26323.msi"
$sha = "36CE01F9EEDBBE6842B7FB4BEDC79D7D4F71983E8ACEB6877B46A07B331C7E19"
if (-not (Test-Path $msi)) {
    $local = Join-Path $env:USERPROFILE "Downloads\winfsp\winfsp-2.2.26323.msi"
    if (Test-Path $local) {
        Copy-Item $local $msi
    } else {
        Invoke-WebRequest -Uri "https://winfsp.dev/rel/winfsp-2.2.26323.msi" -OutFile $msi -UseBasicParsing
    }
}
$hash = (Get-FileHash $msi -Algorithm SHA256).Hash
if ($hash -ne $sha) { throw "WinFsp MSI hash mismatch: $hash" }

$iscc = "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $iscc)) { $iscc = "C:\Program Files\Inno Setup 6\ISCC.exe" }
if (-not (Test-Path $iscc)) { throw "Inno Setup 6 not found: install it first." }

& $iscc "installer.iss"
& $iscc "/DBundleWinFsp=1" "installer.iss"

Get-FileHash "dist\PanshFS-Setup-Online.exe" -Algorithm SHA256
Get-FileHash "dist\PanshFS-Setup-Offline.exe" -Algorithm SHA256
Write-Host "Built dist\PanshFS-Setup-Online.exe and dist\PanshFS-Setup-Offline.exe" -ForegroundColor Green
