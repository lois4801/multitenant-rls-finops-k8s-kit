import test from "node:test";
import assert from "node:assert/strict";
import { evaluatePolicy, DEFAULT_BUDGET_CAP } from "./index.ts";

test("allows clean compliant payload", () => {
  const res = evaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", 0);
  assert.equal(res.decision, "ALLOW");
  assert.equal(res.riskScore, 0);
  assert.equal(res.matchedRules.length, 0);
});

test("flags medium-risk payload and masks finding", () => {
  const res = evaluatePolicy("tenant_id=acme rls_ctx=set finops_warn=85pct k8s_cost_label=present", 0);
  assert.equal(res.decision, "FLAG");
  assert.ok(res.matchedRules.length >= 1);
  assert.notEqual(res.sanitizedText, "tenant_id=acme rls_ctx=set finops_warn=85pct k8s_cost_label=present");
});

test("blocks high-risk payload with multiple violations", () => {
  const res = evaluatePolicy("tenant_id=acme rls_ctx=unset tenant_mismatch=true", 0);
  assert.equal(res.decision, "BLOCK");
  assert.ok(res.riskScore >= 60);
  assert.ok(res.matchedRules.length >= 1);
});

test("blocks when FinOps budget cap is exceeded", () => {
  const res = evaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", DEFAULT_BUDGET_CAP + 10);
  assert.equal(res.decision, "BLOCK");
  assert.equal(res.budgetExceeded, true);
  assert.ok(res.matchedRules.includes("budget_cap_exceeded"));
});
