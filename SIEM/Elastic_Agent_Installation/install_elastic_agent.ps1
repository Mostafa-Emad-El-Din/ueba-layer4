<#
.SYNOPSIS
    Installs (or offers to uninstall) Elastic Agent on Windows.

.DESCRIPTION
    Detects the CPU architecture (x86_64 / arm64), downloads the matching
    Windows build if it is not already staged, and enrolls the agent
    into Fleet. If Elastic Agent is already installed, offers to uninstall it.

    Either edit the CONFIGURATION section below with your token/URL and run
    the script as-is, or leave it untouched and pass -EnrollmentToken/-e and
    -Url/-u on the command line instead. Run from an elevated
    (Administrator) PowerShell.

.PARAMETER EnrollmentToken
    Fleet enrollment token (alias: -e). Overrides $ConfigEnrollmentToken.

.PARAMETER Url
    Fleet Server URL (alias: -u). Overrides $ConfigFleetServerUrl.

.PARAMETER NonInteractive
    Non-interactive install (alias: -n). Maps to --non-interactive.

.PARAMETER Insecure
    Allow insecure / self-signed Fleet Server cert (alias: -i). Maps to --insecure.

.EXAMPLE
    # Values taken from the CONFIGURATION section below (edit the file first)
    powershell -ExecutionPolicy Bypass -File .\install_elastic_agent.ps1

.EXAMPLE
    # Values passed on the command line instead (no file edits needed)
    powershell -ExecutionPolicy Bypass -File .\install_elastic_agent.ps1 -e <enrollment_token> -u https://<fleet-server-ip>:8220 -n -i
#>

[CmdletBinding()]
param(
    [Alias('e')][string]$EnrollmentToken,
    [Alias('u')][string]$Url,
    [Alias('n')][switch]$NonInteractive,
    [Alias('i')][switch]$Insecure
)

# ---------------------------------------------------------------------------
# 1. Configuration - edit these before running, OR leave as-is and pass
#    -EnrollmentToken/-e and -Url/-u on the command line instead. A value
#    passed on the command line always overrides the one set here.
# ---------------------------------------------------------------------------

$ElasticAgentVersion = "9.5.1"

# Fleet enrollment token (can be set here or passed with -e)
$ConfigEnrollmentToken = "Place_enrollment_token"

# Fleet Server URL, e.g. https://<fleet-server-ip>:8220 (can be set here or passed with -u)
$ConfigFleetServerUrl = "https://Fleet-IP:8220"

# Non-interactive mode toggle (can be set here or passed with -n)
$ConfigNonInteractive = $true

# Insecure/self-signed cert toggle (can be set here or passed with -i)
$ConfigInsecure = $true

# Directory that holds (or should hold) the Elastic Agent binary/archive
$AgentBasePath = "C:\elastic-agent"

# Default install path Elastic Agent itself uses once "install" has run
$DefaultInstallPath = "C:\Program Files\Elastic\Agent\elastic-agent.exe"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

function Write-Log  { param([string]$Message) Write-Host "[INFO]  $Message" }
function Write-Warn { param([string]$Message) Write-Host "[WARN]  $Message" -ForegroundColor Yellow }
function Write-Err  { param([string]$Message) Write-Host "[ERROR] $Message" -ForegroundColor Red }

function Test-Administrator {
    $identity  = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Get-Arch {
    # Queries the actual OS architecture directly via CIM (works correctly
    # even if this script runs under a 32-bit PowerShell on a 64-bit OS,
    # unlike reading $env:PROCESSOR_ARCHITECTURE).
    $systemType = (Get-CimInstance -ClassName Win32_ComputerSystem).SystemType
    switch -Wildcard ($systemType) {
        "x64-based*"   { return "x86_64" }
        "ARM64-based*" { return "arm64" }
        default        { return $null }
    }
}

function Read-YesNo {
    param([string]$Prompt)
    $answer = (Read-Host "$Prompt [y/N]").Trim().ToLower()
    return ($answer -eq "y" -or $answer -eq "yes")
}

# ---------------------------------------------------------------------------
# Path / URL setup
# ---------------------------------------------------------------------------

function Get-AgentPaths {
    param([string]$Arch)

    $dirName     = "elastic-agent-$ElasticAgentVersion-windows-$Arch"
    $archiveName = "$dirName.zip"
    $installDir  = Join-Path $AgentBasePath $dirName

    return @{
        BasePath               = $AgentBasePath
        DirName                = $dirName
        ArchiveName            = $archiveName
        DownloadUrl            = "https://artifacts.elastic.co/downloads/beats/elastic-agent/$archiveName"
        InstallDir             = $installDir
        AgentBinary            = Join-Path $installDir "elastic-agent.exe"
        DefaultInstalledBinary = $DefaultInstallPath
    }
}

# ---------------------------------------------------------------------------
# 2. Check whether Elastic Agent is already present
# ---------------------------------------------------------------------------

function Uninstall-Agent {
    param([string]$DefaultBinary)

    Write-Log "Uninstalling Elastic Agent..."
    if (Test-Path -LiteralPath $DefaultBinary -PathType Leaf) {
        & $DefaultBinary uninstall --force
        if ($LASTEXITCODE -ne 0) {
            Write-Err "Uninstall exited with code $LASTEXITCODE."
            exit $LASTEXITCODE
        }
        Write-Log "Elastic Agent uninstalled successfully."
    }
    else {
        Write-Warn "Installed binary not found at the expected uninstall path; please remove manually."
    }
}

function Test-ExistingInstallation {
    param($Paths)

    # Only the default installed-service path indicates a real, active
    # installation. The staged/extracted copy under $Paths.AgentBinary is
    # just downloaded archive contents (left over from a previous run)
    # and must NOT be treated as "already installed".
    $defaultBinary = $Paths.DefaultInstalledBinary

    if (Test-Path -LiteralPath $defaultBinary -PathType Leaf) {
        Write-Log "Elastic Agent appears to already be installed."
        if (Read-YesNo "Do you want to uninstall it now?") {
            Uninstall-Agent -DefaultBinary $defaultBinary
            exit 0
        }
        else {
            Write-Log "No changes made. Exiting."
            exit 0
        }
    }
    else {
        Write-Log "Elastic Agent was not found at the default install path ('$defaultBinary')."
    }
}

# ---------------------------------------------------------------------------
# 3. Download Elastic Agent if it isn't present in the specified path
# ---------------------------------------------------------------------------

function Get-Agent {
    param($Paths, [string]$Arch)

    Write-Log "Elastic Agent binary not found at '$($Paths.AgentBinary)'."
    Write-Log "Detected architecture: $Arch"

    if (-not (Read-YesNo "Do you want to download version $ElasticAgentVersion now?")) {
        Write-Err "Elastic Agent is required to continue. Exiting."
        exit 1
    }

    if (-not (Test-Path -LiteralPath $Paths.BasePath)) {
        New-Item -ItemType Directory -Path $Paths.BasePath -Force | Out-Null
    }

    $tmpArchive = Join-Path $env:TEMP $Paths.ArchiveName

    Write-Log "Downloading Elastic Agent from $($Paths.DownloadUrl) ..."
    try {
        # Windows PowerShell 5.1 may default to older TLS; artifacts.elastic.co needs 1.2+
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = 'SilentlyContinue'   # much faster downloads on 5.1
        Invoke-WebRequest -Uri $Paths.DownloadUrl -OutFile $tmpArchive -UseBasicParsing
    }
    catch {
        Write-Err "Download failed: $($_.Exception.Message)"
        exit 1
    }

    Write-Log "Extracting to $($Paths.BasePath) ..."
    try {
        Expand-Archive -LiteralPath $tmpArchive -DestinationPath $Paths.BasePath -Force
    }
    catch {
        Write-Err "Extraction failed: $($_.Exception.Message)"
        exit 1
    }

    Remove-Item -LiteralPath $tmpArchive -Force -ErrorAction SilentlyContinue

    Write-Log "Elastic Agent downloaded and extracted to $($Paths.InstallDir)."
}

# ---------------------------------------------------------------------------
# 4. Install / enroll Elastic Agent
# ---------------------------------------------------------------------------

function Install-Agent {
    param(
        $Paths,
        [bool]$IsNonInteractive,
        [bool]$IsInsecure,
        [string]$Token,
        [string]$Url
    )

    $agentBinary = $Paths.AgentBinary

    if (-not (Test-Path -LiteralPath $agentBinary -PathType Leaf)) {
        Write-Err "Elastic Agent binary still not found at '$agentBinary'. Aborting."
        exit 1
    }

    if ($Token -like "REPLACE_WITH_*") {
        Write-Err "Enrollment token is still the placeholder. Set `$ConfigEnrollmentToken or pass -e <token>."
        exit 1
    }
    if ([string]::IsNullOrWhiteSpace($Url) -or $Url -like "*Fleet-ip*") {
        Write-Err "Fleet Server URL is still the placeholder. Set `$ConfigFleetServerUrl in the CONFIGURATION section, or pass -u <url>."
        exit 1
    }

    Write-Log "Installing Elastic Agent..."

    $installArgs = @(
        "install",
        "--url=$Url",
        "--enrollment-token=$Token"
    )
    if ($IsNonInteractive) { $installArgs += "--non-interactive" }
    if ($IsInsecure)       { $installArgs += "--insecure" }

    & $agentBinary @installArgs
    if ($LASTEXITCODE -ne 0) {
        Write-Err "Elastic Agent install command exited with code $LASTEXITCODE."
        exit $LASTEXITCODE
    }

    Write-Log "Elastic Agent installation complete."
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

function Main {
    $token          = if ($EnrollmentToken) { $EnrollmentToken } else { $ConfigEnrollmentToken }
    $fleetUrl       = if ($Url)             { $Url }             else { $ConfigFleetServerUrl }
    $nonInteractive = $NonInteractive.IsPresent -or $ConfigNonInteractive
    $insecure       = $Insecure.IsPresent -or $ConfigInsecure

    if (-not (Test-Administrator)) {
        Write-Err "This script must be run as Administrator."
        exit 1
    }

    $arch = Get-Arch
    if (-not $arch) {
        Write-Err "Unsupported CPU architecture. Elastic Agent only ships x86_64 and arm64 builds."
        exit 1
    }

    $paths = Get-AgentPaths -Arch $arch

    Test-ExistingInstallation -Paths $paths

    if (-not (Test-Path -LiteralPath $paths.AgentBinary -PathType Leaf)) {
        Get-Agent -Paths $paths -Arch $arch
    }

    Install-Agent -Paths $paths `
                  -IsNonInteractive $nonInteractive `
                  -IsInsecure $insecure `
                  -Token $token `
                  -Url $fleetUrl
}

Main
