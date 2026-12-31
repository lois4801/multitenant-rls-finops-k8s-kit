<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="multitenant-rls-finops-k8s-kit — PostgreSQL RLS, FinOps kill-switch, Kafka/NATS DLQ, and Kubernetes VPC" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-B45309?style=flat-square)
![IaC](https://img.shields.io/badge/IaC-K8s%20%2B%20Helm%20VPC-D97706?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live App](https://img.shields.io/badge/Live%20Platform-Lodeeka-B45309?style=flat-square)](https://lodeeka.com)

<p>Enterprise multi-tenant governance and Infrastructure-as-Code (IaC) blueprint combining <strong>PostgreSQL Row-Level Security (RLS) tenant isolation, Financial Operations (FinOps) budget kill-switches, Kafka/NATS Dead-Letter Queue (DLQ) event adapters, and hardened Kubernetes/Helm Virtual Private Cloud (VPC) manifests</strong>.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** review the 4 scoped merged [Pull Requests](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/pulls?q=is%3Apr+is%3Amerged), confirm Continuous Integration (CI) validates both Python engines and all Kubernetes/Helm manifests, and visit [Lodeeka](https://lodeeka.com) or [engrjaylois.lodeeka.com](https://engrjaylois.lodeeka.com).

## What Is This Repository For? (Plain-English Overview)

Serving multiple enterprise customers on shared Artificial Intelligence (AI) infrastructure requires four non-negotiable safeguards: strict tenant data isolation at the database layer, real-time spend limits so runaway sessions never blow up cloud bills, reliable asynchronous event delivery, and hardened container deployment templates.

**`multitenant-rls-finops-k8s-kit`** packages all four governance pillars into one verifiable repository:
1. **PostgreSQL Row-Level Security (RLS) Generator & Verifier**: Generates safe `ENABLE` + `FORCE ROW LEVEL SECURITY` policies bound to `app.current_tenant_id` and verifies zero cross-tenant data leakage.
2. **FinOps Spend Metering & Kill-Switch**: Tracks per-session and per-tenant token spend, emits warnings at 80% utilization, and engages a hard kill-switch at 100% until explicitly reset.
3. **Kafka & NATS Event-Bus Adapters**: Defines clean `KafkaAdapterSpec` and `NatsAdapterSpec` contracts plus an `InMemoryEventBus` with idempotency deduplication, bounded retries, and automatic Dead-Letter Queue (DLQ) routing.
4. **Hardened Kubernetes (`k8s/`) & Helm (`charts/`) VPC Blueprints**: Includes non-root security contexts, read-only root filesystems, CPU/memory limits, health probes, Horizontal Pod Autoscaler (HPA), and default-deny Ingress/Egress `NetworkPolicy` rules verified automatically by `pytest`.

## Animated Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="Multi-Tenant RLS, FinOps Kill-Switch, and VPC Governance Workflow Process" width="850">
</div>

**Plain-English Explanation:** Every incoming multi-tenant request carries a Universally Unique Identifier (UUID) `tenant_id` context (Step 01). PostgreSQL Row-Level Security (RLS) enforces database-level isolation with zero cross-tenant leakage (Step 02). The FinOps metering engine checks session and monthly budgets, issuing warnings at 80% and blocking overrun calls at 100% (Step 03). Asynchronous events flow through idempotent Kafka/NATS adapters with Dead-Letter Queue (DLQ) protection for poison messages (Step 04), all running inside hardened Kubernetes and Helm VPC pods across the **Lodeeka Platform** (Step 05).

## Architecture & Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="Enterprise Multi-Tenant VPC Architecture and Data Flow" width="850">
</div>

**Plain-English Explanation:** This four-layer architecture shows how defense-in-depth governance protects every microservice: PostgreSQL RLS enforces tenant boundaries at the storage layer, FinOps caps protect compute budgets, the Kafka/NATS event backbone guarantees reliable delivery, and CI-validated Kubernetes/Helm VPC manifests unify deployments across **Wayline**, **Shieldra**, **Trueline**, **Wardline**, and **Locentra**.

> [!IMPORTANT]
> This public repository is a 100% standalone, zero-private-IP infrastructure and governance blueprint. All private production secrets, cluster endpoints, and Lodeeka application internals remain strictly off GitHub.

## Quick Start

```bash
pip install -e ".[dev]"
pytest -v --tb=short
python -m multitenant_rls_finops_k8s_kit --root .
```

<details>
<summary><strong>Click to expand sample governance suite CLI JSON output</strong></summary>

```json
{
  "all_passed": true,
  "rls_verification": {
    "table_name": "ai_audit_events",
    "passed": true,
    "cross_tenant_leak_count": 0
  },
  "finops_demo": [
    { "action": "allow", "tenant_spend_usd": 0.5, "kill_switch_engaged": false },
    { "action": "kill_switch_block", "tenant_spend_usd": 5.25, "kill_switch_engaged": true }
  ],
  "manifest_checks_passed": 9
}
```

</details>

## Design Decisions, Tradeoffs & Known Limitations

- **`FORCE ROW LEVEL SECURITY` by Default**: Prevents even table-owner roles from accidentally bypassing tenant filters during migrations or ad-hoc queries.
- **SQL Identifier Allow-Listing**: `generate_rls_policy_sql` validates all schema, table, and column names against a strict regex to block SQL injection at policy-generation time.
- **Zero-Dependency Manifest Linting in CI**: Validates Kubernetes security contexts, resource limits, probes, and `NetworkPolicy` Ingress/Egress isolation without requiring a live cluster in GitHub Actions.
- **Known Scope Boundary**: Uses an in-memory event bus and static manifest checks for deterministic unit testing; production clusters pair these blueprints with live PostgreSQL, Kafka/NATS brokers, and `helm template` + admission controllers.

## Scoped Pull Request History

| PR | Branch | Scope |
|---|---|---|
| [#1](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/pull/1) | `feat/core-schemas` | PostgreSQL RLS, FinOps budget, Kafka/NATS DLQ, and Kubernetes manifest schemas + unit tests |
| [#2](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/pull/2) | `feat/core-engine` | RLS SQL generator/verifier, FinOps kill-switch, Kafka/NATS DLQ bus, and hardened `k8s/` + `charts/` VPC manifests |
| [#3](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/pull/3) | `feat/cli-and-audit` | Governance verifier CLI, NDJSON audit exporter, and end-to-end integration tests |
| [#4](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/pull/4) | `docs/animated-readme-and-architecture` | Dark/Light animated SVG hero banners, 2 studio-grade animated GIFs, and executive `README.md` |
