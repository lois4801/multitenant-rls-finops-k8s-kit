// Multi-Tenant RLS Isolation & FinOps Quota Guard — Java 21 Reference Implementation (multitenant-rls-finops-k8s-kit)
import java.util.*;

public final class CoreEngine {
    public record PolicyRule(String id, String token, int weight, String mask) {}
    public record PolicyEvaluation(String decision, int riskScore, List<String> matchedRules, String sanitizedText, boolean budgetExceeded) {}

    public static final int BLOCK_THRESHOLD = 60;
    public static final int FLAG_THRESHOLD = 25;
    public static final double DEFAULT_BUDGET_CAP = 250.0;

    public static final List<PolicyRule> DEFAULT_RULES = List.of(
        new PolicyRule("cross_tenant_query", "tenant_mismatch=true", 80, "[BLOCK_RLS_VIOLATION]"),
        new PolicyRule("missing_rls_context", "rls_ctx=unset", 65, "[BLOCK_NO_RLS]"),
        new PolicyRule("quota_soft_warning", "finops_warn=85pct", 30, "[FLAG_QUOTA_WARN]"),
        new PolicyRule("untagged_k8s_pod", "k8s_cost_label=missing", 25, "[FLAG_COST_TAG]")
    );

    public static PolicyEvaluation evaluatePolicy(String input, double spendUsd, double budgetCapUsd) {
        String lower = input.toLowerCase(Locale.ROOT);
        int risk = 0;
        List<String> matched = new ArrayList<>();
        String sanitized = input;

        for (PolicyRule r : DEFAULT_RULES) {
            if (lower.contains(r.token().toLowerCase(Locale.ROOT))) {
                risk += r.weight();
                matched.add(r.id());
                sanitized = sanitized.replaceAll("(?i)" + java.util.regex.Pattern.quote(r.token()), r.mask());
            }
        }

        boolean budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded) {
            risk += BLOCK_THRESHOLD;
            matched.add("budget_cap_exceeded");
        }

        String decision = risk >= BLOCK_THRESHOLD ? "BLOCK" : (risk >= FLAG_THRESHOLD ? "FLAG" : "ALLOW");
        return new PolicyEvaluation(decision, risk, List.copyOf(matched), sanitized, budgetExceeded);
    }
}
