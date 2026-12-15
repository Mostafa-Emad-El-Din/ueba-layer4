# install_chrome.ps1
# Downloads and silently installs Google Chrome (64-bit Enterprise MSI) on Windows Server.
# Run in PowerShell as Administrator.

$ErrorActionPreference = "Stop"

# Ensure TLS 1.2 on older Windows Server / PowerShell builds
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$chromeUrl = "https://dl.google.com/dl/edgedl/chrome/install/googlechromestandaloneenterprise64.msi"
$installerPath = Join-Path $env:TEMP "googlechromestandaloneenterprise64.msi"

Write-Host "[INFO] Downloading Google Chrome 64-bit MSI..."
Invoke-WebRequest -Uri $chromeUrl -OutFile $installerPath -UseBasicParsing

Write-Host "[INFO] Installing Google Chrome silently..."
$proc = Start-Process -FilePath "msiexec.exe" -ArgumentList "/i `"$installerPath`" /qn /norestart" -Wait -PassThru

if ($proc.ExitCode -ne 0 -and $proc.ExitCode -ne 3010) {
    throw "[ERROR] Chrome installation failed with exit code $($proc.ExitCode)."
}

Remove-Item -Path $installerPath -Force -ErrorAction SilentlyContinue
Write-Host "[INFO] Google Chrome installed successfully."
