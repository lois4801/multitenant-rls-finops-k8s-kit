// Multi-Tenant RLS Isolation & FinOps Quota Guard — TypeScript Reference Implementation (multitenant-rls-finops-k8s-kit)

export interface PolicyRule {
  id: string;
  token: string;
  weight: number;
  mask: string;
}

export interface PolicyEvaluation {
  decision: "ALLOW" | "FLAG" | "BLOCK";
  riskScore: number;
  matchedRules: string[];
  sanitizedText: string;
  budgetExceeded: boolean;
}

export const DEFAULT_RULES: readonly PolicyRule[] = [
  {
    "id": "cross_tenant_query",
    "token": "tenant_mismatch=true",
    "weight": 80,
    "mask": "[BLOCK_RLS_VIOLATION]"
  },
  {
    "id": "missing_rls_context",
    "token": "rls_ctx=unset",
    "weight": 65,
    "mask": "[BLOCK_NO_RLS]"
  },
  {
    "id": "quota_soft_warning",
    "token": "finops_warn=85pct",
    "weight": 30,
    "mask": "[FLAG_QUOTA_WARN]"
  },
  {
    "id": "untagged_k8s_pod",
    "token": "k8s_cost_label=missing",
    "weight": 25,
    "mask": "[FLAG_COST_TAG]"
  }
];

export const BLOCK_THRESHOLD = 60;
export const FLAG_THRESHOLD = 25;
export const DEFAULT_BUDGET_CAP = 250.0;

export function evaluatePolicy(
  input: string,
  spendUsd = 0,
  budgetCapUsd = DEFAULT_BUDGET_CAP,
  rules: readonly PolicyRule[] = DEFAULT_RULES,
): PolicyEvaluation {
  const lower = input.toLowerCase();
  let riskScore = 0;
  const matchedRules: string[] = [];
  let sanitizedText = input;

  for (const rule of rules) {
    if (lower.includes(rule.token.toLowerCase())) {
      riskScore += rule.weight;
      matchedRules.push(rule.id);
      sanitizedText = sanitizedText.split(rule.token).join(rule.mask);
      if (sanitizedText === input) {
        const idx = sanitizedText.toLowerCase().indexOf(rule.token.toLowerCase());
        if (idx >= 0) sanitizedText = sanitizedText.slice(0, idx) + rule.mask + sanitizedText.slice(idx + rule.token.length);
      }
    }
  }

  const budgetExceeded = spendUsd > budgetCapUsd;
  if (budgetExceeded) {
    riskScore += BLOCK_THRESHOLD;
    matchedRules.push("budget_cap_exceeded");
  }

  const decision: "ALLOW" | "FLAG" | "BLOCK" =
    riskScore >= BLOCK_THRESHOLD ? "BLOCK" : riskScore >= FLAG_THRESHOLD ? "FLAG" : "ALLOW";

  return { decision, riskScore, matchedRules, sanitizedText, budgetExceeded };
}
