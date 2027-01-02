// Package rlsfinops provides the Go implementation of Multi-Tenant RLS Isolation & FinOps Quota Guard.
package rlsfinops

import "strings"

type PolicyRule struct {
	ID     string
	Token  string
	Weight int
	Mask   string
}

type PolicyEvaluation struct {
	Decision       string
	RiskScore      int
	MatchedRules   []string
	SanitizedText  string
	BudgetExceeded bool
}

const (
	BlockThreshold   = 60
	FlagThreshold    = 25
	DefaultBudgetCap = 250.0
)

var DefaultRules = []PolicyRule{
	{ID: "cross_tenant_query", Token: "tenant_mismatch=true", Weight: 80, Mask: "[BLOCK_RLS_VIOLATION]"},
	{ID: "missing_rls_context", Token: "rls_ctx=unset", Weight: 65, Mask: "[BLOCK_NO_RLS]"},
	{ID: "quota_soft_warning", Token: "finops_warn=85pct", Weight: 30, Mask: "[FLAG_QUOTA_WARN]"},
	{ID: "untagged_k8s_pod", Token: "k8s_cost_label=missing", Weight: 25, Mask: "[FLAG_COST_TAG]"},
}

func EvaluatePolicy(input string, spendUSD float64, budgetCapUSD float64, rules []PolicyRule) PolicyEvaluation {
	if len(rules) == 0 {
		rules = DefaultRules
	}
	lower := strings.ToLower(input)
	risk := 0
	matched := []string{}
	sanitized := input

	for _, r := range rules {
		if strings.Contains(lower, strings.ToLower(r.Token)) {
			risk += r.Weight
			matched = append(matched, r.ID)
			sanitized = replaceCaseInsensitive(sanitized, r.Token, r.Mask)
		}
	}

	budgetExceeded := spendUSD > budgetCapUSD
	if budgetExceeded {
		risk += BlockThreshold
		matched = append(matched, "budget_cap_exceeded")
	}

	decision := "ALLOW"
	if risk >= BlockThreshold {
		decision = "BLOCK"
	} else if risk >= FlagThreshold {
		decision = "FLAG"
	}

	return PolicyEvaluation{
		Decision:       decision,
		RiskScore:      risk,
		MatchedRules:   matched,
		SanitizedText:  sanitized,
		BudgetExceeded: budgetExceeded,
	}
}

func replaceCaseInsensitive(src, token, mask string) string {
	lowerSrc := strings.ToLower(src)
	lowerTok := strings.ToLower(token)
	idx := strings.Index(lowerSrc, lowerTok)
	if idx < 0 {
		return src
	}
	return src[:idx] + mask + replaceCaseInsensitive(src[idx+len(token):], token, mask)
}
