# UEBA Feature Specification (ECS-Aligned)

This document describes the behavioral features Layer 4 computes from Layer 3 ECS events across **Authentication**, **Process**, and **Network** telemetry.

The machine-readable source of truth is [`specs/features.yaml`](../specs/features.yaml), validated against [`src/ueba/ecs_fields.py`](../src/ueba/ecs_fields.py) by `tests/test_feature_spec.py`.

---

## Authentication Features

**Rationale:** Detect brute-force attempts, credential stuffing, after-hours access, and lateral movement across hosts.

| Name | Entity | Aggregation | Window | Baseline | ECS Fields |
|------|--------|-------------|--------|----------|------------|
| `auth_login_count` | `user` | `count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `user.name` |
| `auth_failed_login_count` | `user` | `count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `event.outcome`, `user.name` |
| `auth_failed_login_ratio` | `user` | `ratio` | `1h` | `mean_std` | `@timestamp`, `event.category`, `event.outcome`, `user.name` |
| `auth_after_hours_login_count` | `user` | `count_after_hours` | `1d` | `mean_std` | `@timestamp`, `event.category`, `user.name` |
| `auth_distinct_source_ips` | `user` | `distinct_count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `user.name`, `source.ip` |
| `auth_distinct_hosts` | `user` | `distinct_count` | `1d` | `mean_std` | `@timestamp`, `event.category`, `user.name`, `host.name` |
| `auth_first_seen_host_rate` | `user` | `novelty_rate` | `1d` | `rarity` | `@timestamp`, `event.category`, `user.name`, `host.name` |
| `auth_consecutive_failures_then_success` | `user` | `sequence_count` | `1h` | `rarity` | `@timestamp`, `event.category`, `event.outcome`, `user.name` |

---

## Process Features

**Rationale:** Detect living-off-the-land binaries, privilege escalation, and suspicious parent-child execution chains (e.g., Office → shell).

| Name | Entity | Aggregation | Window | Baseline | ECS Fields |
|------|--------|-------------|--------|----------|------------|
| `proc_execution_count` | `host` | `count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `host.name`, `process.name` |
| `proc_distinct_names` | `host` | `distinct_count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `host.name`, `process.name` |
| `proc_rare_process_count` | `user` | `rare_count` | `1d` | `rarity` | `@timestamp`, `event.category`, `user.name`, `process.name`, `process.executable` |
| `proc_privileged_count` | `user` | `filtered_count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `user.name`, `process.name`, `process.command_line` |
| `proc_suspicious_parent_child_count` | `host` | `pair_match_count` | `1h` | `rarity` | `@timestamp`, `event.category`, `host.name`, `process.parent.name`, `process.name` |

---

## Network Features

**Rationale:** Detect data exfiltration, horizontal/vertical scanning, C2 beaconing, and non-standard port tunneling.

| Name | Entity | Aggregation | Window | Baseline | ECS Fields |
|------|--------|-------------|--------|----------|------------|
| `net_bytes_out` | `host` | `sum` | `1h` | `mean_std` | `@timestamp`, `event.category`, `host.name`, `source.bytes`, `network.direction` |
| `net_bytes_in` | `host` | `sum` | `1h` | `mean_std` | `@timestamp`, `event.category`, `host.name`, `destination.bytes`, `network.direction` |
| `net_connection_count` | `ip` | `count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `source.ip` |
| `net_distinct_dest_ips` | `ip` | `distinct_count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `source.ip`, `destination.ip` |
| `net_distinct_dest_ports` | `ip` | `distinct_count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `source.ip`, `destination.port` |
| `net_rare_dest_ip_count` | `host` | `rare_count` | `1d` | `rarity` | `@timestamp`, `event.category`, `host.name`, `destination.ip` |
| `net_nonstandard_port_count` | `host` | `filtered_count` | `1h` | `mean_std` | `@timestamp`, `event.category`, `host.name`, `destination.port`, `network.protocol` |

---

## Open Questions for the Team

1. **Layer 3 (Youssef Mohammed):** Confirm exact ECS field names for `network.direction` (`outbound` vs `egress`), `source.bytes` vs `network.bytes`, and `event.outcome` values (`success`/`failure`).
2. **Layer 3 / Lab Ops:** What timezone and business-hours window (e.g., `08:00–18:00` local vs UTC) should `auth_after_hours_login_count` use?
3. **Layer 5B:** Confirm final severity thresholds (`medium`, `high`, `critical`) before W3 scoring calibration.
