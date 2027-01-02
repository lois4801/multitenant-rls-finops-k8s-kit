-- Analytical & Governance Audit Queries (multitenant-rls-finops-k8s-kit)
SELECT decision, COUNT(*) AS event_count, ROUND(AVG(risk_score), 2) AS avg_risk_score
FROM tenant_rls_finops_ledger
GROUP BY decision
ORDER BY event_count DESC;

SELECT guardrail_event, COUNT(*) AS violations, MAX(risk_score) AS peak_risk
FROM tenant_rls_finops_ledger
WHERE decision IN ('FLAG', 'BLOCK')
GROUP BY guardrail_event
ORDER BY peak_risk DESC;

SELECT ROUND(SUM(spend_usd), 2) AS total_spend_usd,
       SUM(CASE WHEN decision = 'BLOCK' THEN 1 ELSE 0 END) AS blocked_events
FROM tenant_rls_finops_ledger;
