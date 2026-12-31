from pathlib import Path
import pytest

from multitenant_rls_finops_k8s_kit.event_bus import InMemoryEventBus, KafkaAdapterSpec, NatsAdapterSpec
from multitenant_rls_finops_k8s_kit.finops_engine import FinOpsMeteringEngine
from multitenant_rls_finops_k8s_kit.manifest_validator import validate_k8s_and_helm_directory
from multitenant_rls_finops_k8s_kit.rls_engine import generate_rls_policy_sql, verify_rls_isolation
from multitenant_rls_finops_k8s_kit.schemas import BudgetPolicy, BusEnvelope, SpendAction, TenantPolicySpec, UsageEvent

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_rls_policy_generation_and_zero_leak_verification():
    spec = TenantPolicySpec("ai_sessions")
    sql = generate_rls_policy_sql(spec)
    rows = [
        {"id": 1, "tenant_id": "11111111-1111-1111-1111-111111111111", "note": "A"},
        {"id": 2, "tenant_id": "22222222-2222-2222-2222-222222222222", "note": "B"},
    ]
    res = verify_rls_isolation(spec, sql, rows, "11111111-1111-1111-1111-111111111111")
    assert res.passed is True
    assert res.cross_tenant_leak_count == 0


def test_rls_rejects_unsafe_sql_identifier():
    with pytest.raises(ValueError):
        generate_rls_policy_sql(TenantPolicySpec("sessions; DROP TABLE users;--"))


def test_finops_engine_warns_at_80_pct_and_engages_kill_switch_over_cap():
    engine = FinOpsMeteringEngine()
    engine.register_policy(BudgetPolicy("tenant-alpha", monthly_limit_usd=10.0, session_limit_usd=8.0, warn_ratio=0.80))

    d1 = engine.meter_usage(UsageEvent("tenant-alpha", "sess-1", 1000, 500, 3.0))
    assert d1.action == SpendAction.ALLOW

    d2 = engine.meter_usage(UsageEvent("tenant-alpha", "sess-2", 2000, 1000, 5.5))
    assert d2.action == SpendAction.WARN

    d3 = engine.meter_usage(UsageEvent("tenant-alpha", "sess-3", 2000, 1000, 2.0))
    assert d3.action == SpendAction.KILL_SWITCH_BLOCK
    assert d3.kill_switch_engaged is True

    # Subsequent calls stay blocked until explicit reset
    d4 = engine.meter_usage(UsageEvent("tenant-alpha", "sess-4", 100, 50, 0.01))
    assert d4.action == SpendAction.KILL_SWITCH_BLOCK
    engine.reset_kill_switch("tenant-alpha")
    d5 = engine.meter_usage(UsageEvent("tenant-alpha", "sess-4", 100, 50, 0.01))
    assert d5.action == SpendAction.WARN


def test_event_bus_deduplicates_idempotency_keys_and_routes_poison_messages_to_dlq():
    kafka_spec = KafkaAdapterSpec("kafka-vpc.internal:9092", "finops-workers")
    nats_spec = NatsAdapterSpec(("nats://nats-vpc.internal:4222",), "AI_EVENTS")
    assert kafka_spec.security_protocol == "SASL_SSL"
    assert nats_spec.max_deliver == 3

    bus = InMemoryEventBus(max_retries=2)
    env_ok = BusEnvelope("m-1", "idem-1", "ai.usage", "t-1", {"cost": 0.05})
    env_dup = BusEnvelope("m-2", "idem-1", "ai.usage", "t-1", {"cost": 0.05})
    env_bad = BusEnvelope("m-3", "idem-bad", "ai.usage", "t-1", {"poison": True})

    assert bus.publish(env_ok) is True
    assert bus.publish(env_dup) is False
    assert bus.publish(env_bad) is True

    def handler(e: BusEnvelope) -> None:
        if e.payload.get("poison"):
            raise RuntimeError("Schema parse failure")

    delivered = bus.dispatch("ai.usage", handler)
    assert delivered == 1
    assert len(bus.dlq_records) == 1
    assert bus.dlq_records[0].dead_letter_topic == "ai.usage.dlq"


def test_k8s_and_helm_vpc_manifests_pass_all_security_checks():
    results = validate_k8s_and_helm_directory(REPO_ROOT)
    assert len(results) >= 8
    assert all(r.passed for r in results), [r.to_dict() for r in results if not r.passed]
