#include <assert.h>
#include <stdio.h>

typedef struct {
    int decision;
    int risk_score;
    int matched_count;
    int budget_exceeded;
} PolicyResult;

PolicyResult evaluate_policy(const char *input, double spend_usd, double budget_cap_usd);

int main(void) {
    PolicyResult clean = evaluate_policy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", 0.0, 250.0);
    assert(clean.decision == 0 && clean.risk_score == 0);

    PolicyResult flagged = evaluate_policy("tenant_id=acme rls_ctx=set finops_warn=85pct k8s_cost_label=present", 0.0, 250.0);
    assert(flagged.decision == 1 && flagged.matched_count >= 1);

    PolicyResult blocked = evaluate_policy("tenant_id=acme rls_ctx=unset tenant_mismatch=true", 0.0, 250.0);
    assert(blocked.decision == 2 && blocked.risk_score >= 60);

    PolicyResult over = evaluate_policy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", 250.0 + 10.0, 250.0);
    assert(over.decision == 2 && over.budget_exceeded == 1);

    printf("C11 test_core passed (4/4)\n");
    return 0;
}
