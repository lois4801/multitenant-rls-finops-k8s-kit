"""NDJSON governance audit logger for RLS, FinOps, and K8s/Helm compliance checks."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any


def build_governance_ndjson(events: list[dict[str, Any]]) -> str:
    ts = datetime.now(timezone.utc).isoformat()
    return "\n".join(json.dumps({"timestamp_utc": ts, **ev}, sort_keys=True) for ev in events)
