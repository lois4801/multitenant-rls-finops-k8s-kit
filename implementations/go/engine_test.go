package rlsfinops

import "testing"

func TestEvaluatePolicyAllow(t *testing.T) {
	res := EvaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", 0, DefaultBudgetCap, nil)
	if res.Decision != "ALLOW" || res.RiskScore != 0 {
		t.Fatalf("expected ALLOW with score 0, got %+v", res)
	}
}

func TestEvaluatePolicyFlag(t *testing.T) {
	res := EvaluatePolicy("tenant_id=acme rls_ctx=set finops_warn=85pct k8s_cost_label=present", 0, DefaultBudgetCap, nil)
	if res.Decision != "FLAG" || len(res.MatchedRules) == 0 {
		t.Fatalf("expected FLAG with matches, got %+v", res)
	}
}

func TestEvaluatePolicyBlock(t *testing.T) {
	res := EvaluatePolicy("tenant_id=acme rls_ctx=unset tenant_mismatch=true", 0, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || res.RiskScore < BlockThreshold {
		t.Fatalf("expected BLOCK, got %+v", res)
	}
}

func TestEvaluatePolicyBudgetKillSwitch(t *testing.T) {
	res := EvaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", DefaultBudgetCap+10, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || !res.BudgetExceeded {
		t.Fatalf("expected budget kill-switch BLOCK, got %+v", res)
	}
}
