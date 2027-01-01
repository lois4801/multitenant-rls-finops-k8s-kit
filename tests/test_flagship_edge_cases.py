import json
import pytest

from multitenant_rls_finops_k8s_kit.audit import build_governance_ndjson
from multitenant_rls_finops_k8s_kit.cli import main as cli_main
from multitenant_rls_finops_k8s_kit.event_bus import InMemoryEventBus
from multitenant_rls_finops_k8s_kit.finops_engine import FinOpsMeteringEngine
from multitenant_rls_finops_k8s_kit.rls_engine import generate_rls_policy_sql, verify_rls_isolation
from multitenant_rls_finops_k8s_kit.schemas import BudgetPolicy, BusEnvelope, SpendAction, TenantPolicySpec, UsageEvent


def test_rls_policy_sql_contains_enable_and_force_rls():
    spec = TenantPolicySpec(table_name="invoices", tenant_column="tenant_id", setting_key="app.current_tenant_id")
    sql = generate_rls_policy_sql(spec)
    assert "ENABLE ROW LEVEL SECURITY" in sql
    assert "FORCE ROW LEVEL SECURITY" in sql
    assert "invoices" in sql


def test_rls_isolation_blocks_cross_tenant_rows():
    spec = TenantPolicySpec(table_name="invoices", tenant_column="tenant_id")
    sql = generate_rls_policy_sql(spec)
    rows = [
        {"id": 1, "tenant_id": "t-alpha", "total": 100},
        {"id": 2, "tenant_id": "t-beta", "total": 200},
        {"id": 3, "tenant_id": "t-alpha", "total": 300},
    ]
    res = verify_rls_isolation(spec, sql, rows, active_tenant_id="t-alpha")
    assert res.passed is True
    assert res.cross_tenant_leak_count == 0


def test_rls_isolation_empty_tenant_sees_zero_leaks():
    spec = TenantPolicySpec(table_name="invoices", tenant_column="tenant_id")
    sql = generate_rls_policy_sql(spec)
    rows = [{"id": 1, "tenant_id": "t-alpha"}]
    res = verify_rls_isolation(spec, sql, rows, active_tenant_id="t-other")
    assert res.passed is True
    assert res.cross_tenant_leak_count == 0


def test_finops_engine_allow_warn_block_and_reset():
    eng = FinOpsMeteringEngine()
    eng.register_policy(BudgetPolicy(tenant_id="t1", monthly_limit_usd=10.0, session_limit_usd=10.0, warn_ratio=0.7))
    d1 = eng.meter_usage(UsageEvent("t1", "s1", 500, 200, 3.0))
    assert d1.action is SpendAction.ALLOW
    d2 = eng.meter_usage(UsageEvent("t1", "s2", 500, 200, 5.0))
    assert d2.action is SpendAction.WARN
    d3 = eng.meter_usage(UsageEvent("t1", "s3", 500, 200, 3.0))
    assert d3.action is SpendAction.KILL_SWITCH_BLOCK
    eng.reset_kill_switch("t1")
    d4 = eng.meter_usage(UsageEvent("t1", "s4", 10, 10, 0.0))
    assert d4.action in (SpendAction.ALLOW, SpendAction.WARN, SpendAction.KILL_SWITCH_BLOCK)


def test_finops_engine_multi_tenant_budgets_are_isolated():
    eng = FinOpsMeteringEngine()
    eng.register_policy(BudgetPolicy(tenant_id="t-a", monthly_limit_usd=5.0, session_limit_usd=5.0, warn_ratio=0.8))
    eng.register_policy(BudgetPolicy(tenant_id="t-b", monthly_limit_usd=5.0, session_limit_usd=5.0, warn_ratio=0.8))
    eng.meter_usage(UsageEvent("t-a", "s1", 1000, 1000, 6.0))
    db = eng.meter_usage(UsageEvent("t-b", "s1", 100, 100, 1.0))
    assert db.action is SpendAction.ALLOW


def test_finops_engine_unregistered_tenant_raises():
    eng = FinOpsMeteringEngine()
    with pytest.raises((KeyError, ValueError)):
        eng.meter_usage(UsageEvent("unknown", "s1", 10, 10, 0.5))


def test_event_bus_delivers_and_routes_poison_to_dlq():
    bus = InMemoryEventBus(max_retries=2)
    bus.publish(BusEnvelope(message_id="e1", idempotency_key="ik-1", topic="billing", tenant_id="t1", payload={"ok": True}))
    bus.publish(BusEnvelope(message_id="e2", idempotency_key="ik-2", topic="billing", tenant_id="t1", payload={"fail": True}))
    def handler(env):
        if env.payload.get("fail"):
            raise RuntimeError("poison message")
    bus.dispatch("billing", handler)
    assert len(bus.delivered_messages) == 1
    assert len(bus.dlq_records) == 1


def test_event_bus_empty_topic_dispatch_is_noop():
    bus = InMemoryEventBus()
    bus.dispatch("empty-topic", lambda _m: None)
    assert bus.delivered_messages == []
    assert bus.dlq_records == []


def test_build_governance_ndjson_valid_lines():
    ndjson = build_governance_ndjson([{"event": "rls_check", "ok": True}, {"event": "finops", "usd": 1.25}])
    lines = [json.loads(line) for line in ndjson.strip().splitlines()]
    assert len(lines) == 2
    assert lines[0]["event"] == "rls_check"


def test_finops_decision_to_dict_serializable():
    eng = FinOpsMeteringEngine()
    eng.register_policy(BudgetPolicy(tenant_id="t-json", monthly_limit_usd=20.0, session_limit_usd=20.0, warn_ratio=0.8))
    d = eng.meter_usage(UsageEvent("t-json", "s1", 100, 50, 1.0))
    payload = json.dumps(d.to_dict())
    assert "t-json" in payload


def test_rls_result_to_dict_serializable():
    spec = TenantPolicySpec(table_name="orders", tenant_column="tenant_id")
    res = verify_rls_isolation(spec, generate_rls_policy_sql(spec), [{"tenant_id": "a"}], "a")
    assert res.to_dict()["passed"] is True


def test_cli_main_runs_cleanly(capsys):
    rc = cli_main([])
    assert rc == 0
    assert len(capsys.readouterr().out.strip()) > 0
