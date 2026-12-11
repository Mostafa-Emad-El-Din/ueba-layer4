# SIEM Cluster & Index Templates

Elasticsearch 9.x component and index templates, Dev Tools commands, and deployment script for the **UEBA** cluster (`node-1` master, `node-2` & `node-3` data/ingest/ml/transform).

## Folder Structure

```text
SIEM/
├── README.md
├── apply_templates.sh
├── kibana-dev-tools.md
└── templates/
    ├── 01-ueba-ecs-common.json
    ├── 02-logs-pfsense-template.json
    ├── 03-logs-pox-template.json
    ├── 04-ueba-detections-template.json
    ├── 05-ueba-actions-template.json
    └── 06-ueba-receipts-template.json
```

## Templates Included

| File | Template Name | Pattern | Type | Purpose |
| --- | --- | --- | --- | --- |
| `01-ueba-ecs-common.json` | `ueba-ecs-common` | — | Component Template | Shared settings (`1` shard, `1` replica) and common ECS, GeoIP, Risk Score, Entity Criticality, and Owner Role fields |
| `02-logs-pfsense-template.json` | `logs-pfsense-template` | `logs-pfsense-*` | Data Stream (`priority: 200`) | Inherits `ueba-ecs-common` + NAT, DNS, and Squid Proxy URL/HTTP/User-Agent fields |
| `03-logs-pox-template.json` | `logs-pox-template` | `logs-pox-*` | Data Stream (`priority: 200`) | Inherits `ueba-ecs-common` + OpenFlow/POX fields (`dpid`, `table_id`, `priority`, `cookie`, counters, ports) |
| `04-ueba-detections-template.json` | `ueba-detections-template` | `ueba-detections-*` | Regular Index (`priority: 200`) | Layer 4 UEBA detections aligned with `schemas/detection.schema.json` + baseline freeze tracking (`baseline_frozen`, `baseline_freeze_start`, `baseline_freeze_end`, `baseline_freeze_released_at`) |
| `05-ueba-actions-template.json` | `ueba-actions-template` | `ueba-actions-*` | Regular Index (`priority: 200`) | Layer 5/6 active enforcement state, policy verdict, target DPID, and TTL |
| `06-ueba-receipts-template.json` | `ueba-receipts-template` | `ueba-receipts-*` | Regular Index (`priority: 200`) | Layer 6 verification (`s_ctrl`, `n_post`), baseline freeze windows, analyst verdicts, and SHA-256 hash-chained audit trail |

## How to Apply

### Option 1: Automated Script (`apply_templates.sh`)

Run from the `siem` server (or any host that can reach Elasticsearch):

```bash
cd SIEM
chmod +x apply_templates.sh
ES_URL="https://10.0.2.129:9200" ES_USER="elastic" ES_PASS="your-password" ./apply_templates.sh
```

### Option 2: Kibana Dev Tools

Open **Management → Dev Tools** in Kibana and run the `PUT` commands in [`kibana-dev-tools.md`](./kibana-dev-tools.md) in order (`01` → `06`).

## Unified Search Across All Telemetry

Once templates and Elastic Agent / Packetbeat are configured, query all telemetry sources together using:

```text
logs-*,packetbeat-*
```

* **Kibana Data View:** `logs-*,packetbeat-*`
* **Layer 4 Python queries:** `index="logs-*,packetbeat-*"`
