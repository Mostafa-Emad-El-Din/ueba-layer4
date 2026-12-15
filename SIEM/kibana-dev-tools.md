# Kibana Dev Tools Commands

Run these commands in order inside **Kibana -> Management -> Dev Tools**.

## 0. ueba-logs (Index Lifecycle Policy)

```json
PUT _ilm/policy/ueba-logs
{
  "policy": {
    "phases": {
      "hot": {
        "actions": {
          "rollover": {
            "max_age": "30d",
            "max_primary_shard_size": "50gb"
          }
        }
      }
    }
  }
}
```

## 1. ueba-ecs-common (Component Template)

```json
PUT _component_template/ueba-ecs-common
{
  "template": {
    "settings": {
      "number_of_shards": 1,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "@timestamp": { "type": "date" },
        "ecs": {
          "properties": {
            "version": { "type": "keyword" }
          }
        },
        "message": { "type": "text" },
        "tags": { "type": "keyword" },
        "event": {
          "properties": {
            "created": { "type": "date" },
            "ingested": { "type": "date" },
            "kind": { "type": "keyword" },
            "category": { "type": "keyword" },
            "type": { "type": "keyword" },
            "code": { "type": "keyword" },
            "outcome": { "type": "keyword" },
            "action": { "type": "keyword" },
            "reason": { "type": "keyword" },
            "dataset": { "type": "keyword" },
            "provider": { "type": "keyword" },
            "id": { "type": "keyword" },
            "hash": { "type": "keyword" },
            "original": { "type": "keyword", "index": false, "doc_values": false },
            "duration": { "type": "long" },
            "sequence": { "type": "long" },
            "severity": { "type": "long" },
            "risk_score": { "type": "float" },
            "risk_score_norm": { "type": "float" }
          }
        },
        "host": {
          "properties": {
            "id": { "type": "keyword" },
            "name": { "type": "keyword" },
            "ip": { "type": "ip" },
            "type": { "type": "keyword" },
            "architecture": { "type": "keyword" },
            "os": {
              "properties": {
                "name": { "type": "keyword" },
                "type": { "type": "keyword" }
              }
            },
            "geo": {
              "properties": {
                "name": { "type": "keyword" }
              }
            }
          }
        },
        "user": {
          "properties": {
            "id": { "type": "keyword" },
            "name": { "type": "keyword" },
            "domain": { "type": "keyword" },
            "roles": { "type": "keyword" },
            "effective": {
              "properties": {
                "name": { "type": "keyword" }
              }
            },
            "target": {
              "properties": {
                "name": { "type": "keyword" }
              }
            },
            "risk": {
              "properties": {
                "calculated_score": { "type": "float" }
              }
            }
          }
        },
        "source": {
          "properties": {
            "ip": { "type": "ip" },
            "port": { "type": "long" },
            "mac": { "type": "keyword" },
            "bytes": { "type": "long" },
            "packets": { "type": "long" },
            "geo": {
              "properties": {
                "location": { "type": "geo_point" },
                "country_name": { "type": "keyword" },
                "country_iso_code": { "type": "keyword" },
                "city_name": { "type": "keyword" },
                "continent_name": { "type": "keyword" },
                "region_name": { "type": "keyword" }
              }
            },
            "as": {
              "properties": {
                "number": { "type": "long" },
                "organization": {
                  "properties": {
                    "name": { "type": "keyword" }
                  }
                }
              }
            }
          }
        },
        "destination": {
          "properties": {
            "ip": { "type": "ip" },
            "port": { "type": "long" },
            "mac": { "type": "keyword" },
            "bytes": { "type": "long" },
            "packets": { "type": "long" },
            "geo": {
              "properties": {
                "location": { "type": "geo_point" },
                "country_name": { "type": "keyword" },
                "country_iso_code": { "type": "keyword" },
                "city_name": { "type": "keyword" },
                "continent_name": { "type": "keyword" },
                "region_name": { "type": "keyword" }
              }
            },
            "as": {
              "properties": {
                "number": { "type": "long" },
                "organization": {
                  "properties": {
                    "name": { "type": "keyword" }
                  }
                }
              }
            }
          }
        },
        "network": {
          "properties": {
            "bytes": { "type": "long" },
            "packets": { "type": "long" },
            "transport": { "type": "keyword" },
            "protocol": { "type": "keyword" },
            "type": { "type": "keyword" },
            "direction": { "type": "keyword" },
            "community_id": { "type": "keyword" },
            "name": { "type": "keyword" },
            "zone": { "type": "keyword" },
            "vlan": {
              "properties": {
                "id": { "type": "keyword" }
              }
            }
          }
        },
        "observer": {
          "properties": {
            "id": { "type": "keyword" },
            "name": { "type": "keyword" },
            "type": { "type": "keyword" },
            "vendor": { "type": "keyword" },
            "product": { "type": "keyword" },
            "ingress": {
              "properties": {
                "interface": {
                  "properties": {
                    "name": { "type": "keyword" }
                  }
                }
              }
            },
            "egress": {
              "properties": {
                "interface": {
                  "properties": {
                    "name": { "type": "keyword" }
                  }
                }
              }
            }
          }
        },
        "process": {
          "properties": {
            "name": { "type": "keyword" },
            "pid": { "type": "long" },
            "entity_id": { "type": "keyword" },
            "executable": { "type": "keyword" },
            "command_line": { "type": "wildcard" },
            "hash": {
              "properties": {
                "sha256": { "type": "keyword" }
              }
            },
            "parent": {
              "properties": {
                "pid": { "type": "long" },
                "name": { "type": "keyword" }
              }
            }
          }
        },
        "file": {
          "properties": {
            "path": { "type": "keyword" },
            "name": { "type": "keyword" },
            "size": { "type": "long" },
            "hash": {
              "properties": {
                "sha256": { "type": "keyword" }
              }
            }
          }
        },
        "registry": {
          "properties": {
            "path": { "type": "keyword" },
            "value": { "type": "keyword" }
          }
        },
        "winlog": {
          "properties": {
            "logon": {
              "properties": {
                "type": { "type": "keyword" }
              }
            }
          }
        },
        "rule": {
          "properties": {
            "id": { "type": "keyword" },
            "name": { "type": "keyword" },
            "category": { "type": "keyword" }
          }
        },
        "related": {
          "properties": {
            "ip": { "type": "ip" },
            "user": { "type": "keyword" }
          }
        },
        "agent": {
          "properties": {
            "id": { "type": "keyword" },
            "name": { "type": "keyword" },
            "type": { "type": "keyword" },
            "version": { "type": "keyword" }
          }
        },
        "log": {
          "properties": {
            "level": { "type": "keyword" },
            "file": {
              "properties": {
                "path": { "type": "keyword" }
              }
            }
          }
        },
        "service": {
          "properties": {
            "name": { "type": "keyword" }
          }
        },
        "url": {
          "properties": {
            "domain": { "type": "keyword" }
          }
        },
        "http": {
          "properties": {
            "request": {
              "properties": {
                "method": { "type": "keyword" }
              }
            },
            "response": {
              "properties": {
                "status_code": { "type": "long" }
              }
            }
          }
        },
        "threat": {
          "properties": {
            "tactic": {
              "properties": {
                "name": { "type": "keyword" }
              }
            },
            "technique": {
              "properties": {
                "id": { "type": "keyword" },
                "name": { "type": "keyword" }
              }
            }
          }
        },
        "ueba": {
          "properties": {
            "parser_version": { "type": "keyword" },
            "quality_status": { "type": "keyword" },
            "asset_owner": { "type": "keyword" },
            "owner_role_risk": { "type": "keyword" },
            "entity_criticality": { "type": "float" }
          }
        }
      }
    }
  }
}
```

## 2. logs-pfsense-template (Data Stream)

```json
PUT _index_template/logs-pfsense-template
{
  "index_patterns": ["logs-pfsense-*"],
  "data_stream": {},
  "priority": 200,
  "composed_of": ["ueba-ecs-common"],
  "template": {
    "settings": {
      "index.lifecycle.name": "ueba-logs"
    },
    "mappings": {
      "properties": {
        "source": {
          "properties": {
            "nat": {
              "properties": {
                "ip": { "type": "ip" },
                "port": { "type": "long" }
              }
            }
          }
        },
        "destination": {
          "properties": {
            "nat": {
              "properties": {
                "ip": { "type": "ip" },
                "port": { "type": "long" }
              }
            }
          }
        },
        "dns": {
          "properties": {
            "question": {
              "properties": {
                "name": { "type": "keyword" },
                "type": { "type": "keyword" }
              }
            },
            "response_code": { "type": "keyword" },
            "resolved_ip": { "type": "ip" }
          }
        },
        "url": {
          "properties": {
            "original": { "type": "keyword" },
            "full": { "type": "wildcard" },
            "path": { "type": "keyword" },
            "scheme": { "type": "keyword" },
            "port": { "type": "long" }
          }
        },
        "http": {
          "properties": {
            "request": {
              "properties": {
                "mime_type": { "type": "keyword" }
              }
            },
            "response": {
              "properties": {
                "mime_type": { "type": "keyword" },
                "bytes": { "type": "long" }
              }
            }
          }
        },
        "user_agent": {
          "properties": {
            "original": { "type": "keyword" }
          }
        }
      }
    }
  }
}
```

## 3. logs-pox-template (Data Stream)

```json
PUT _index_template/logs-pox-template
{
  "index_patterns": ["logs-pox-*"],
  "data_stream": {},
  "priority": 200,
  "composed_of": ["ueba-ecs-common"],
  "template": {
    "settings": {
      "index.lifecycle.name": "ueba-logs"
    },
    "mappings": {
      "properties": {
        "openflow": {
          "properties": {
            "dpid": { "type": "keyword" },
            "table_id": { "type": "long" },
            "priority": { "type": "long" },
            "cookie": { "type": "keyword" },
            "idle_timeout": { "type": "long" },
            "hard_timeout": { "type": "long" },
            "duration_sec": { "type": "long" },
            "packet_count": { "type": "long" },
            "byte_count": { "type": "long" },
            "in_port": { "type": "long" },
            "out_port": { "type": "long" },
            "actions": { "type": "keyword" },
            "event_type": { "type": "keyword" }
          }
        }
      }
    }
  }
}
```

## 4. ueba-detections-template (Regular Index)

```json
PUT _index_template/ueba-detections-template
{
  "index_patterns": ["ueba-detections-*"],
  "priority": 200,
  "template": {
    "settings": {
      "number_of_shards": 1,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "@timestamp": { "type": "date" },
        "schema_version": { "type": "keyword" },
        "detection_id": { "type": "keyword" },
        "created_at": { "type": "date" },
        "source": { "type": "keyword" },
        "entity": {
          "properties": {
            "type": { "type": "keyword" },
            "id": { "type": "keyword" }
          }
        },
        "entity_criticality": { "type": "float" },
        "owner_role_risk": { "type": "keyword" },
        "network_zone": { "type": "keyword" },
        "window": {
          "properties": {
            "start": { "type": "date" },
            "end": { "type": "date" }
          }
        },
        "anomaly_type": { "type": "keyword" },
        "risk_score": { "type": "float" },
        "severity": { "type": "keyword" },
        "confidence": { "type": "float" },
        "model_scores": {
          "properties": {
            "statistical": { "type": "float" },
            "isolation_forest": { "type": "float" },
            "graph": { "type": "float" }
          }
        },
        "top_signals": {
          "properties": {
            "name": { "type": "keyword" },
            "contribution": { "type": "float" },
            "observed_value": { "type": "float" },
            "baseline_value": { "type": "float" },
            "description": { "type": "text" }
          }
        },
        "evidence": {
          "properties": {
            "index": { "type": "keyword" },
            "doc_id": { "type": "keyword" },
            "timestamp": { "type": "date" }
          }
        },
        "tags": { "type": "keyword" },
        "explanation": { "type": "text" },
        "status": { "type": "keyword" },
        "analyst_verdict": { "type": "keyword" },
        "baseline_frozen": { "type": "boolean" },
        "baseline_freeze_start": { "type": "date" },
        "baseline_freeze_end": { "type": "date" },
        "baseline_freeze_released_at": { "type": "date" }
      }
    }
  }
}
```

## 5. ueba-actions-template (Regular Index)

```json
PUT _index_template/ueba-actions-template
{
  "index_patterns": ["ueba-actions-*"],
  "priority": 200,
  "template": {
    "settings": {
      "number_of_shards": 1,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "@timestamp": { "type": "date" },
        "action_id": { "type": "keyword" },
        "detection_id": { "type": "keyword" },
        "entity_id": { "type": "keyword" },
        "target_dpid": { "type": "keyword" },
        "rule_id": { "type": "keyword" },
        "status": { "type": "keyword" },
        "policy_verdict": { "type": "keyword" },
        "ttl_seconds": { "type": "long" },
        "expires_at": { "type": "date" }
      }
    }
  }
}
```

## 6. ueba-receipts-template (Regular Index)

```json
PUT _index_template/ueba-receipts-template
{
  "index_patterns": ["ueba-receipts-*"],
  "priority": 200,
  "template": {
    "settings": {
      "number_of_shards": 1,
      "number_of_replicas": 1
    },
    "mappings": {
      "properties": {
        "@timestamp": { "type": "date" },
        "receipt_id": { "type": "keyword" },
        "action_id": { "type": "keyword" },
        "detection_id": { "type": "keyword" },
        "verification_status": { "type": "keyword" },
        "verification_reason": { "type": "text" },
        "s_ctrl": {
          "properties": {
            "state": { "type": "keyword" },
            "switch_dpid": { "type": "keyword" },
            "rule_id": { "type": "keyword" },
            "checked_at": { "type": "date" }
          }
        },
        "n_post": {
          "properties": {
            "allowed_count": { "type": "long" },
            "blocked_count": { "type": "long" },
            "window_start": { "type": "date" },
            "window_end": { "type": "date" },
            "telemetry_fresh": { "type": "boolean" }
          }
        },
        "evidence_refs": { "type": "keyword" },
        "baseline_freeze_start": { "type": "date" },
        "baseline_freeze_end": { "type": "date" },
        "analyst_verdict": { "type": "keyword" },
        "analyst_id": { "type": "keyword" },
        "approval_ref": { "type": "keyword" },
        "prev_hash": { "type": "keyword" },
        "record_hash": { "type": "keyword" }
      }
    }
  }
}
```
