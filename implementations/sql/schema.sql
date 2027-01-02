-- Multi-Tenant RLS Isolation & FinOps Quota Guard — SQLite Schema & Synthetic Audit Seed (multitenant-rls-finops-k8s-kit)
CREATE TABLE IF NOT EXISTS tenant_rls_finops_ledger (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    tenant_id TEXT NOT NULL,
    guardrail_event TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('ALLOW', 'FLAG', 'BLOCK')),
    spend_usd REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

INSERT INTO tenant_rls_finops_ledger (tenant_id, guardrail_event, risk_score, decision, spend_usd, created_at) VALUES
('rec-001', 'compliant', 0, 'ALLOW', 0.42, '2027-01-01T10:00:00Z'),
('rec-002', 'cross_tenant_query', 25, 'FLAG', 1.15, '2027-01-01T10:05:00Z'),
('rec-003', 'missing_rls_context', 75, 'BLOCK', 2.10, '2027-01-01T10:12:00Z'),
('rec-004', 'cross_tenant_query', 65, 'BLOCK', 0.95, '2027-01-01T10:20:00Z');
