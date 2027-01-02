<div align="center">

<img src="assets/hero-banner.svg" alt="multitenant-rls-finops-k8s-kit — Deep Pine & Burnished Jade" width="1000">

<br/>

[![CI](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/multitenant-rls-finops-k8s-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-0A1A17?style=flat-square&labelColor=10B981)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Multi-Tenant RLS, FinOps & K8s Governance Kit</strong> — PostgreSQL Row-Level Security SQL generator & isolation verifier, per-tenant FinOps hard kill-switches, DLQ event bus, and K8s/Helm manifest validation.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="multitenant-rls-finops-k8s-kit — Architecture Data Flow" width="940">
</div>

**What this visual shows and why it matters:** Traces multi-tenant requests through PostgreSQL Row-Level Security isolation, real-time FinOps spend metering with hard kill-switches, DLQ-backed event dispatch, and Kubernetes manifest validation.

### Visual 2: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="multitenant-rls-finops-k8s-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Demonstrates tenant isolation proof, progressive budget warning/blocking, and poison-message dead-lettering.

---

## 2. Why This Matters

B2B SaaS AI platforms live or die by two invariants: zero cross-tenant data leakage and hard per-tenant AI spend caps. This kit automates PostgreSQL FORCE ROW LEVEL SECURITY verification, real-time FinOps budget kill-switches, dead-letter event bus routing, and Kubernetes/Helm security validation.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `rls_engine.py` | generate_rls_policy_sql, verify_rls_isolation | Generates PostgreSQL RLS DDL and proves zero cross-tenant row visibility |
| `finops_engine.py` | FinOpsMeteringEngine | Tracks per-tenant token spend with ALLOW → WARN → KILL_SWITCH_BLOCK enforcement |
| `event_bus.py` | InMemoryEventBus, KafkaAdapterSpec, NatsAdapterSpec | Idempotent message dispatch with retry limits and automatic DLQ routing |
| `manifest_validator.py / cli.py` | validate_k8s_and_helm_directory, multitenant-kit CLI | Audits Kubernetes/Helm manifests and emits NDJSON governance reports |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
multitenant-kit
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **Multi-Tenant RLS Isolation & FinOps Quota Guard** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Deep Pine & Burnished Jade` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
