// Multi-Tenant RLS Isolation & FinOps Quota Guard — C# / .NET 8 Reference Implementation (multitenant-rls-finops-k8s-kit)
using System.Text.RegularExpressions;

namespace MultitenantRlsFinops;

public sealed record PolicyRule(string Id, string Token, int Weight, string Mask);
public sealed record PolicyEvaluation(string Decision, int RiskScore, IReadOnlyList<string> MatchedRules, string SanitizedText, bool BudgetExceeded);

public static class CoreEngine
{
    public const int BlockThreshold = 60;
    public const int FlagThreshold = 25;
    public const double DefaultBudgetCap = 250.0;

    public static readonly IReadOnlyList<PolicyRule> DefaultRules = new[]
    {
        new PolicyRule("cross_tenant_query", "tenant_mismatch=true", 80, "[BLOCK_RLS_VIOLATION]"),
        new PolicyRule("missing_rls_context", "rls_ctx=unset", 65, "[BLOCK_NO_RLS]"),
        new PolicyRule("quota_soft_warning", "finops_warn=85pct", 30, "[FLAG_QUOTA_WARN]"),
        new PolicyRule("untagged_k8s_pod", "k8s_cost_label=missing", 25, "[FLAG_COST_TAG]")
    };

    public static PolicyEvaluation EvaluatePolicy(string input, double spendUsd = 0.0, double budgetCapUsd = DefaultBudgetCap)
    {
        var lower = input.ToLowerInvariant();
        var risk = 0;
        var matched = new List<string>();
        var sanitized = input;

        foreach (var rule in DefaultRules)
        {
            if (lower.Contains(rule.Token.ToLowerInvariant(), StringComparison.Ordinal))
            {
                risk += rule.Weight;
                matched.Add(rule.Id);
                sanitized = Regex.Replace(sanitized, Regex.Escape(rule.Token), rule.Mask, RegexOptions.IgnoreCase);
            }
        }

        var budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded)
        {
            risk += BlockThreshold;
            matched.Add("budget_cap_exceeded");
        }

        var decision = risk >= BlockThreshold ? "BLOCK" : risk >= FlagThreshold ? "FLAG" : "ALLOW";
        return new PolicyEvaluation(decision, risk, matched, sanitized, budgetExceeded);
    }
}
