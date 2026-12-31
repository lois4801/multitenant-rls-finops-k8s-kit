"""Typed schemas for PostgreSQL RLS isolation, FinOps spend caps, Kafka/NATS event buses, and K8s/Helm validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


@dataclass(frozen=True)
class TenantPolicySpec:
    table_name: str
    schema_name: str = "public"
    tenant_column: str = "tenant_id"
    setting_key: str = "app.current_tenant_id"
    force_rls: bool = True


@dataclass(frozen=True)
class RlsVerificationResult:
    table_name: str
    passed: bool
    checks: dict[str, bool]
    cross_tenant_leak_count: int
    details: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "table_name": self.table_name,
            "passed": self.passed,
            "checks": dict(self.checks),
            "cross_tenant_leak_count": self.cross_tenant_leak_count,
            "details": self.details,
        }


class SpendAction(str, Enum):
    ALLOW = "allow"
    WARN = "warn"
    KILL_SWITCH_BLOCK = "kill_switch_block"


@dataclass(frozen=True)
class BudgetPolicy:
    tenant_id: str
    monthly_limit_usd: float
    session_limit_usd: float
    warn_ratio: float = 0.80

    def __post_init__(self) -> None:
        if self.monthly_limit_usd <= 0 or self.session_limit_usd <= 0:
            raise ValueError("Budget limits must be positive.")
        if not (0.0 < self.warn_ratio < 1.0):
            raise ValueError("warn_ratio must be strictly between 0 and 1.")


@dataclass(frozen=True)
class UsageEvent:
    tenant_id: str
    session_id: str
    input_tokens: int
    output_tokens: int
    cost_usd: float


@dataclass(frozen=True)
class FinOpsDecision:
    tenant_id: str
    session_id: str
    action: SpendAction
    tenant_spend_usd: float
    session_spend_usd: float
    kill_switch_engaged: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "tenant_id": self.tenant_id,
            "session_id": self.session_id,
            "action": self.action.value,
            "tenant_spend_usd": round(self.tenant_spend_usd, 6),
            "session_spend_usd": round(self.session_spend_usd, 6),
            "kill_switch_engaged": self.kill_switch_engaged,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class BusEnvelope:
    message_id: str
    idempotency_key: str
    topic: str
    tenant_id: str
    payload: dict[str, Any]
    attempts: int = 0


@dataclass(frozen=True)
class DlqRecord:
    envelope: BusEnvelope
    error_reason: str
    dead_letter_topic: str


@dataclass(frozen=True)
class ManifestCheckResult:
    file_path: str
    passed: bool
    findings: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "file_path": self.file_path,
            "passed": self.passed,
            "findings": list(self.findings),
        }
