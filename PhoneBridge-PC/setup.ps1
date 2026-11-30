$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Tools = Join-Path $ProjectRoot 'tools'
$Temp = Join-Path $env:TEMP ('PhoneBridgeSetup-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $Tools, $Temp | Out-Null
try {
    Write-Host 'PhoneBridge PC - downloading Android Platform Tools...' -ForegroundColor Cyan
    $platformZip = Join-Path $Temp 'platform-tools.zip'
    Invoke-WebRequest 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile $platformZip
    $platformDir = Join-Path $Temp 'platform'
    Expand-Archive $platformZip -DestinationPath $platformDir -Force
    $adbDir = Join-Path $platformDir 'platform-tools'
    foreach ($file in @('adb.exe','AdbWinApi.dll','AdbWinUsbApi.dll')) {
        Copy-Item (Join-Path $adbDir $file) $Tools -Force
    }

    Write-Host 'Downloading the latest scrcpy Windows release...' -ForegroundColor Cyan
    $headers = @{ 'User-Agent' = 'PhoneBridge-PC-Setup' }
    $release = Invoke-RestMethod 'https://api.github.com/repos/Genymobile/scrcpy/releases/latest' -Headers $headers
    $asset = $release.assets | Where-Object { $_.name -match 'win64.*\.zip$' } | Select-Object -First 1
    if (-not $asset) { throw 'Could not find the Windows 64-bit scrcpy ZIP in the latest release.' }
    $scrcpyZip = Join-Path $Temp 'scrcpy.zip'
    Invoke-WebRequest $asset.browser_download_url -OutFile $scrcpyZip -Headers $headers
    $scrcpyDir = Join-Path $Temp 'scrcpy'
    Expand-Archive $scrcpyZip -DestinationPath $scrcpyDir -Force
    $exe = Get-ChildItem $scrcpyDir -Filter 'scrcpy.exe' -Recurse | Select-Object -First 1
    if (-not $exe) { throw 'scrcpy.exe was not found in the downloaded archive.' }
    Copy-Item (Join-Path $exe.Directory.FullName '*') $Tools -Recurse -Force

    if (-not (Test-Path (Join-Path $Tools 'adb.exe'))) { throw 'ADB installation verification failed.' }
    if (-not (Test-Path (Join-Path $Tools 'scrcpy.exe'))) { throw 'scrcpy installation verification failed.' }
    Write-Host 'Setup completed successfully. You can now run run.bat.' -ForegroundColor Green
}
catch {
    Write-Host ('Setup failed: ' + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
finally {
    Remove-Item $Temp -Recurse -Force -ErrorAction SilentlyContinue
}
