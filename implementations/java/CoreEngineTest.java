public final class CoreEngineTest {
    private static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    public static void main(String[] args) {
        var clean = CoreEngine.evaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("ALLOW".equals(clean.decision()) && clean.riskScore() == 0, "clean payload must ALLOW");

        var flagged = CoreEngine.evaluatePolicy("tenant_id=acme rls_ctx=set finops_warn=85pct k8s_cost_label=present", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("FLAG".equals(flagged.decision()) && !flagged.matchedRules().isEmpty(), "flagged payload must FLAG");

        var blocked = CoreEngine.evaluatePolicy("tenant_id=acme rls_ctx=unset tenant_mismatch=true", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("BLOCK".equals(blocked.decision()) && blocked.riskScore() >= CoreEngine.BLOCK_THRESHOLD, "blocked payload must BLOCK");

        var over = CoreEngine.evaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", CoreEngine.DEFAULT_BUDGET_CAP + 10.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("BLOCK".equals(over.decision()) && over.budgetExceeded(), "budget cap must BLOCK");
        System.out.println("Java CoreEngineTest passed (4/4)");
    }
}
