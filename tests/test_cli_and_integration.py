import json
from pathlib import Path

from multitenant_rls_finops_k8s_kit.cli import main

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_cli_governance_suite_passes_all_checks(capsys):
    code = main(["--root", str(REPO_ROOT)])
    data = json.loads(capsys.readouterr().out)
    assert code == 0
    assert data["all_passed"] is True
    assert data["rls_verification"]["passed"] is True
    assert data["finops_demo"][1]["kill_switch_engaged"] is True
    assert len(data["manifest_checks"]) >= 8


def test_cli_ndjson_audit_output(capsys):
    code = main(["--root", str(REPO_ROOT), "--ndjson"])
    line = json.loads(capsys.readouterr().out.strip())
    assert code == 0
    assert line["all_passed"] is True
