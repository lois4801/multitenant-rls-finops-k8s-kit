"""Multi-tenant PostgreSQL RLS, FinOps kill-switch, Kafka/NATS DLQ, and Kubernetes/Helm VPC kit."""

from .event_bus import EventBusAdapter, InMemoryEventBus, KafkaAdapterSpec, NatsAdapterSpec
from .finops_engine import FinOpsMeteringEngine
from .manifest_validator import validate_k8s_and_helm_directory
from .rls_engine import generate_rls_policy_sql, verify_rls_isolation
from .schemas import BudgetPolicy, BusEnvelope, FinOpsDecision, SpendAction, TenantPolicySpec, UsageEvent

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "BudgetPolicy",
    "BusEnvelope",
    "EventBusAdapter",
    "FinOpsDecision",
    "FinOpsMeteringEngine",
    "InMemoryEventBus",
    "KafkaAdapterSpec",
    "NatsAdapterSpec",
    "SpendAction",
    "TenantPolicySpec",
    "UsageEvent",
    "generate_rls_policy_sql",
    "validate_k8s_and_helm_directory",
    "verify_rls_isolation",
]
