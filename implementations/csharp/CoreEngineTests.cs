using Xunit;

namespace MultitenantRlsFinops;

public sealed class CoreEngineTests
{
    [Fact]
    public void AllowsCleanPayload()
    {
        var res = CoreEngine.EvaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present");
        Assert.Equal("ALLOW", res.Decision);
        Assert.Equal(0, res.RiskScore);
    }

    [Fact]
    public void FlagsMediumRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("tenant_id=acme rls_ctx=set finops_warn=85pct k8s_cost_label=present");
        Assert.Equal("FLAG", res.Decision);
        Assert.NotEmpty(res.MatchedRules);
    }

    [Fact]
    public void BlocksHighRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("tenant_id=acme rls_ctx=unset tenant_mismatch=true");
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.RiskScore >= CoreEngine.BlockThreshold);
    }

    [Fact]
    public void BlocksWhenBudgetExceeded()
    {
        var res = CoreEngine.EvaluatePolicy("tenant_id=acme rls_ctx=set tenant_mismatch=false k8s_cost_label=present", CoreEngine.DefaultBudgetCap + 10.0);
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.BudgetExceeded);
    }
}
