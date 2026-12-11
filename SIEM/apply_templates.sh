#!/usr/bin/env bash
set -euo pipefail

ES_URL="${ES_URL:-https://localhost:9200}"
ES_USER="${ES_USER:-elastic}"
ES_PASS="${ES_PASS:-}"
CURL_FLAGS="${CURL_FLAGS:--sk}"

if [[ -z "${ES_PASS}" ]]; then
  read -rsp "Enter password for Elasticsearch user '${ES_USER}': " ES_PASS
  echo
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATES_DIR="${SCRIPT_DIR}/templates"

apply_template() {
  local endpoint="$1"
  local file="$2"
  echo "Applying ${file} -> ${endpoint}"
  curl ${CURL_FLAGS} -f -u "${ES_USER}:${ES_PASS}" \
    -X PUT "${ES_URL}/${endpoint}" \
    -H "Content-Type: application/json" \
    -d @"${TEMPLATES_DIR}/${file}"
  echo
}

apply_template "_component_template/ueba-ecs-common" "01-ueba-ecs-common.json"
apply_template "_index_template/logs-pfsense-template" "02-logs-pfsense-template.json"
apply_template "_index_template/logs-pox-template" "03-logs-pox-template.json"
apply_template "_index_template/ueba-detections-template" "04-ueba-detections-template.json"
apply_template "_index_template/ueba-actions-template" "05-ueba-actions-template.json"
apply_template "_index_template/ueba-receipts-template" "06-ueba-receipts-template.json"

echo "All SIEM templates applied successfully."
