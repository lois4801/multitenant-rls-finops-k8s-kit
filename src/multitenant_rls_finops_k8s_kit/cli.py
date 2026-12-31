"""CLI governance verifier for PostgreSQL RLS, FinOps kill-switch, and Kubernetes/Helm VPC manifests."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .audit import build_governance_ndjson
from .finops_engine import FinOpsMeteringEngine
from .manifest_validator import validate_k8s_and_helm_directory
from .rls_engine import generate_rls_policy_sql, verify_rls_isolation
from .schemas import BudgetPolicy, TenantPolicySpec, UsageEvent


def run_governance_suite(root_dir: Path) -> dict[str, object]:
    spec = TenantPolicySpec("ai_audit_events")
    sql = generate_rls_policy_sql(spec)
    rls_res = verify_rls_isolation(
        spec,
        sql,
        [
            {"id": 1, "tenant_id": "11111111-1111-1111-1111-111111111111"},
            {"id": 2, "tenant_id": "22222222-2222-2222-2222-222222222222"},
        ],
        "11111111-1111-1111-1111-111111111111",
    )

    finops = FinOpsMeteringEngine()
    finops.register_policy(BudgetPolicy("tenant-demo", monthly_limit_usd=5.0, session_limit_usd=2.0))
    finops_allow = finops.meter_usage(UsageEvent("tenant-demo", "s-1", 1000, 400, 0.50))
    finops_block = finops.meter_usage(UsageEvent("tenant-demo", "s-2", 5000, 2000, 4.75))

    manifest_results = validate_k8s_and_helm_directory(root_dir)
    all_ok = rls_res.passed and finops_block.kill_switch_engaged and all(m.passed for m in manifest_results)

    return {
        "all_passed": all_ok,
        "rls_verification": rls_res.to_dict(),
        "finops_demo": [finops_allow.to_dict(), finops_block.to_dict()],
        "manifest_checks": [m.to_dict() for m in manifest_results],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify PostgreSQL RLS, FinOps kill-switch, and K8s/Helm VPC manifests.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root containing k8s/ and charts/")
    parser.add_argument("--ndjson", action="store_true", help="Emit NDJSON governance audit log")
    args = parser.parse_args(argv)

    summary = run_governance_suite(args.root)
    if args.ndjson:
        print(build_governance_ndjson([{"event": "governance_suite", "all_passed": summary["all_passed"]}]))
    else:
        print(json.dumps(summary, indent=2))
    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
