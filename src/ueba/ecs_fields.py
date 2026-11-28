"""Single source of truth for ECS (Elastic Common Schema) field names.

All ECS field references across queries, feature specs, and sample data
must come from this module so that reconciling with Layer 3's final ECS
dictionary requires editing only this file.
"""

from __future__ import annotations

# Time
TIMESTAMP = "@timestamp"

# Event classification
EVENT_CATEGORY = "event.category"
EVENT_TYPE = "event.type"
EVENT_ACTION = "event.action"
EVENT_OUTCOME = "event.outcome"
EVENT_DATASET = "event.dataset"

# User
USER_NAME = "user.name"
USER_DOMAIN = "user.domain"

# Host
HOST_NAME = "host.name"
HOST_IP = "host.ip"

# Source / Destination
SOURCE_IP = "source.ip"
SOURCE_PORT = "source.port"
DESTINATION_IP = "destination.ip"
DESTINATION_PORT = "destination.port"

# Network
NETWORK_PROTOCOL = "network.protocol"
NETWORK_BYTES = "network.bytes"
NETWORK_DIRECTION = "network.direction"
SOURCE_BYTES = "source.bytes"
DESTINATION_BYTES = "destination.bytes"

# Process
PROCESS_NAME = "process.name"
PROCESS_EXECUTABLE = "process.executable"
PROCESS_COMMAND_LINE = "process.command_line"
PROCESS_PARENT_NAME = "process.parent.name"
PROCESS_PID = "process.pid"

# Registry of all known ECS fields for validation (e.g. features.yaml cross-check)
ALL_ECS_FIELDS: frozenset[str] = frozenset(
    {
        TIMESTAMP,
        EVENT_CATEGORY,
        EVENT_TYPE,
        EVENT_ACTION,
        EVENT_OUTCOME,
        EVENT_DATASET,
        USER_NAME,
        USER_DOMAIN,
        HOST_NAME,
        HOST_IP,
        SOURCE_IP,
        SOURCE_PORT,
        DESTINATION_IP,
        DESTINATION_PORT,
        NETWORK_PROTOCOL,
        NETWORK_BYTES,
        NETWORK_DIRECTION,
        SOURCE_BYTES,
        DESTINATION_BYTES,
        PROCESS_NAME,
        PROCESS_EXECUTABLE,
        PROCESS_COMMAND_LINE,
        PROCESS_PARENT_NAME,
        PROCESS_PID,
    }
)
