#!/usr/bin/env bash
set -euo pipefail

ES_URL="${ES_URL:-https://localhost:9200}"
ES_USER="${ES_USER:-elastic}"
ES_PASS="${ES_PASS:-}"
ES_CA_CERTS="${ES_CA_CERTS:-}"

read -r -a curl_flags <<< "${CURL_FLAGS:--sS}"
if [[ -n "${ES_CA_CERTS}" ]]; then
  curl_flags+=(--cacert "${ES_CA_CERTS}")
fi

if [[ -z "${ES_PASS}" ]]; then
  read -rsp "Enter password for Elasticsearch user '${ES_USER}': " ES_PASS
  echo
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

apply_json() {
  local endpoint="$1"
  local file="$2"
  echo "Applying ${file} -> ${endpoint}"
  curl "${curl_flags[@]}" -f -u "${ES_USER}:${ES_PASS}" \
    -X PUT "${ES_URL}/${endpoint}" \
    -H "Content-Type: application/json" \
    -d @"${SCRIPT_DIR}/${file}"
  echo
}

apply_json "_ilm/policy/ueba-logs" "policies/ueba-logs-ilm.json"
apply_json "_component_template/ueba-ecs-common" "templates/01-ueba-ecs-common.json"
apply_json "_index_template/logs-pfsense-template" "templates/02-logs-pfsense-template.json"
apply_json "_index_template/logs-pox-template" "templates/03-logs-pox-template.json"
apply_json "_index_template/ueba-detections-template" "templates/04-ueba-detections-template.json"
apply_json "_index_template/ueba-actions-template" "templates/05-ueba-actions-template.json"
apply_json "_index_template/ueba-receipts-template" "templates/06-ueba-receipts-template.json"

echo "The SIEM lifecycle policy and templates were applied successfully."
