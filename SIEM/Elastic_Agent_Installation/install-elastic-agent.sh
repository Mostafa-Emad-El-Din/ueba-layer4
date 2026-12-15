#!/usr/bin/env bash
#
# install-elastic-agent.sh
#
# Installs (or offers to uninstall) Elastic Agent on Linux.
# Works on any CPU architecture (x86_64 / arm64) — the correct Elastic
# Agent build is detected and downloaded automatically.
# Configure the variables below, then run as root/sudo.
#
# Usage:
#   sudo ./install-elastic-agent.sh -e <enrollment_token> -n -i
#
#   -e <token>   Enrollment token (overrides ENROLLMENT_TOKEN below)
#   -n           Non-interactive install (maps to --non-interactive)
#   -i           Allow insecure/self-signed Fleet Server cert (maps to --insecure)
#

set -euo pipefail

# ---------------------------------------------------------------------------
# 1. Environment variables — edit these before running (can be overridden
#    at runtime by the -e / -n / -i script flags below)
# ---------------------------------------------------------------------------

# Elastic Agent version to install (e.g. "9.5.1")
ELASTIC_AGENT_VERSION="9.5.1"

# Fleet enrollment token (can be set here or passed with -e)
ENROLLMENT_TOKEN="REPLACE_WITH_ENROLLMENT_TOKEN"

# Fleet Server URL (the --url flag target), e.g. https://<fleet-server-ip>:8220
FLEET_SERVER_URL="https://REPLACE_WITH_FLEET_SERVER_URL:8220"

# Non-interactive mode toggle (can be set here or passed with -n)
NON_INTERACTIVE="true"

# Insecure/self-signed cert toggle (can be set here or passed with -i)
INSECURE="true"

# Directory that holds (or should hold) the Elastic Agent binary/tarball
AGENT_BASE_PATH="/opt/elastic-agent"

# ---------------------------------------------------------------------------
# Parse script flags: -e <token>, -n, -i
# ---------------------------------------------------------------------------

while getopts ":e:ni" opt; do
    case "${opt}" in
        e)
            ENROLLMENT_TOKEN="${OPTARG}"
            ;;
        n)
            NON_INTERACTIVE="true"
            ;;
        i)
            INSECURE="true"
            ;;
        \?)
            echo "[ERROR] Unknown option: -${OPTARG}" >&2
            echo "Usage: $0 -e <enrollment_token> -n -i" >&2
            exit 1
            ;;
        :)
            echo "[ERROR] Option -${OPTARG} requires an argument." >&2
            exit 1
            ;;
    esac
done

# ---------------------------------------------------------------------------
# Detect CPU architecture and map it to Elastic's naming scheme
# ---------------------------------------------------------------------------

detect_arch() {
    local machine
    machine="$(uname -m)"
    case "${machine}" in
        x86_64|amd64)
            echo "x86_64"
            ;;
        aarch64|arm64)
            echo "arm64"
            ;;
        *)
            echo ""
            ;;
    esac
}

ARCH="$(detect_arch)"

if [[ -z "${ARCH}" ]]; then
    echo "[ERROR] Unsupported CPU architecture: $(uname -m). Elastic Agent only ships x86_64 and arm64 Linux builds." >&2
    exit 1
fi

# Derived values (arch-aware)
AGENT_DIR_NAME="elastic-agent-${ELASTIC_AGENT_VERSION}-linux-${ARCH}"
AGENT_TARBALL="${AGENT_DIR_NAME}.tar.gz"
AGENT_DOWNLOAD_URL="https://artifacts.elastic.co/downloads/beats/elastic-agent/${AGENT_TARBALL}"
AGENT_INSTALL_DIR="${AGENT_BASE_PATH}/${AGENT_DIR_NAME}"
AGENT_BINARY="${AGENT_INSTALL_DIR}/elastic-agent"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

log()  { echo "[INFO]  $*"; }
warn() { echo "[WARN]  $*" >&2; }
err()  { echo "[ERROR] $*" >&2; }

require_root() {
    if [[ "${EUID}" -ne 0 ]]; then
        err "This script must be run as root (use sudo)."
        exit 1
    fi
}

# ---------------------------------------------------------------------------
# 2. Check whether Elastic Agent is already present
# ---------------------------------------------------------------------------

check_existing_installation() {
    # Elastic Agent installs itself under /opt/Elastic/Agent when the
    # "install" subcommand has been run — check that as well as our
    # configured binary path.
    if [[ -x "/opt/Elastic/Agent/elastic-agent" ]] || [[ -x "${AGENT_BINARY}" ]]; then
        log "Elastic Agent appears to already be installed."
        read -r -p "Do you want to uninstall it now? [y/N]: " answer
        case "${answer,,}" in
            y|yes)
                uninstall_agent
                exit 0
                ;;
            *)
                log "No changes made. Exiting."
                exit 0
                ;;
        esac
    else
        log "Elastic Agent was not found at '${AGENT_BASE_PATH}' or the default install path."
    fi
}

uninstall_agent() {
    log "Uninstalling Elastic Agent..."
    if [[ -x "/opt/Elastic/Agent/elastic-agent" ]]; then
        /opt/Elastic/Agent/elastic-agent uninstall --force
        log "Elastic Agent uninstalled successfully."
    else
        warn "Installed binary not found at the expected uninstall path; please remove manually."
    fi
}

# ---------------------------------------------------------------------------
# 3. Download Elastic Agent if it isn't present in the specified path
# ---------------------------------------------------------------------------

download_agent() {
    warn "Elastic Agent binary not found at '${AGENT_BINARY}'."
    log "Detected architecture: ${ARCH} (uname -m: $(uname -m))"
    read -r -p "Do you want to download version ${ELASTIC_AGENT_VERSION} now? [y/N]: " answer
    case "${answer,,}" in
        y|yes)
            mkdir -p "${AGENT_BASE_PATH}"
            log "Downloading Elastic Agent from ${AGENT_DOWNLOAD_URL} ..."
            curl -fL -o "/tmp/${AGENT_TARBALL}" "${AGENT_DOWNLOAD_URL}"

            log "Extracting to ${AGENT_BASE_PATH} ..."
            tar -xzf "/tmp/${AGENT_TARBALL}" -C "${AGENT_BASE_PATH}"
            rm -f "/tmp/${AGENT_TARBALL}"

            log "Elastic Agent downloaded and extracted to ${AGENT_INSTALL_DIR}."
            ;;
        *)
            err "Elastic Agent is required to continue. Exiting."
            exit 1
            ;;
    esac
}

# ---------------------------------------------------------------------------
# 4. Install / enroll Elastic Agent
# ---------------------------------------------------------------------------

install_agent() {
    if [[ ! -x "${AGENT_BINARY}" ]]; then
        err "Elastic Agent binary still not found at '${AGENT_BINARY}'. Aborting."
        exit 1
    fi

    log "Installing Elastic Agent..."

    local extra_flags=()
    if [[ "${NON_INTERACTIVE}" == "true" ]]; then
        extra_flags+=(--non-interactive)
    fi
    if [[ "${INSECURE}" == "true" ]]; then
        extra_flags+=(--insecure)
    fi

    "${AGENT_BINARY}" install \
        --url="${FLEET_SERVER_URL}" \
        --enrollment-token="${ENROLLMENT_TOKEN}" \
        "${extra_flags[@]}"

    log "Elastic Agent installation complete."
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

main() {
    require_root
    check_existing_installation

    if [[ ! -x "${AGENT_BINARY}" ]]; then
        download_agent
    fi

    install_agent
}

main "$@"
