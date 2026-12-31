"""Zero-dependency Kubernetes & Helm VPC security and reliability manifest validator."""

from __future__ import annotations

from pathlib import Path

from .schemas import ManifestCheckResult


def validate_k8s_and_helm_directory(root_dir: Path) -> list[ManifestCheckResult]:
    results: list[ManifestCheckResult] = []
    yaml_files = sorted(list((root_dir / "k8s").glob("*.yaml")) + list((root_dir / "charts").rglob("*.yaml")))

    for path in yaml_files:
        text = path.read_text(encoding="utf-8")
        findings: list[str] = []

        top_kinds = {line.strip() for line in text.splitlines() if line.startswith("kind:")}
        if "kind: Deployment" in top_kinds:
            if "runAsNonRoot: true" not in text:
                findings.append("Missing securityContext.runAsNonRoot: true")
            if "readOnlyRootFilesystem: true" not in text:
                findings.append("Missing securityContext.readOnlyRootFilesystem: true")
            if "resources:" not in text or "limits:" not in text or "requests:" not in text:
                findings.append("Missing container resource requests/limits")
            if "livenessProbe:" not in text or "readinessProbe:" not in text:
                findings.append("Missing livenessProbe or readinessProbe")

        if "kind: NetworkPolicy" in top_kinds:
            if "policyTypes:" not in text:
                findings.append("Missing policyTypes in NetworkPolicy")
            if "Ingress" not in text or "Egress" not in text:
                findings.append("NetworkPolicy must restrict both Ingress and Egress")

        if path.name == "Chart.yaml":
            if "apiVersion: v2" not in text:
                findings.append("Helm Chart.yaml must declare apiVersion: v2")

        results.append(
            ManifestCheckResult(
                file_path=str(path.relative_to(root_dir)),
                passed=len(findings) == 0,
                findings=tuple(findings),
            )
        )
    return results
