import pytest

from multitenant_rls_finops_k8s_kit.schemas import BudgetPolicy, TenantPolicySpec


def test_budget_policy_validates_positive_limits():
    p = BudgetPolicy("tenant-a", monthly_limit_usd=500.0, session_limit_usd=5.0)
    assert p.warn_ratio == 0.80

    with pytest.raises(ValueError):
        BudgetPolicy("tenant-a", monthly_limit_usd=-10.0, session_limit_usd=5.0)
    with pytest.raises(ValueError):
        BudgetPolicy("tenant-a", monthly_limit_usd=100.0, session_limit_usd=5.0, warn_ratio=1.2)


def test_tenant_policy_spec_defaults():
    spec = TenantPolicySpec("ai_audit_events")
    assert spec.schema_name == "public"
    assert spec.tenant_column == "tenant_id"
    assert spec.force_rls is True
