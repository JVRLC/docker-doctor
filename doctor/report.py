"""Aggregate environment checks and recommendations into a report."""

from __future__ import annotations

from .docker import DockerUnavailable, get_client
from .utils import Finding


def run_doctor() -> list[Finding]:
    """Check the local Docker environment for common problems."""
    findings: list[Finding] = []

    try:
        client = get_client()
    except DockerUnavailable as exc:
        findings.append(Finding(name="daemon", status="error", detail=str(exc)))
        return findings

    findings.append(Finding(name="daemon", status="ok", detail="reachable"))

    info = client.info()
    findings.append(Finding(
        name="containers",
        status="ok",
        detail=f"{info.get('ContainersRunning', 0)} running / {info.get('Containers', 0)} total",
    ))

    disk = client.df()
    reclaimable = sum(
        image.get("Size", 0) - image.get("SharedSize", 0)
        for image in disk.get("Images", [])
        if image.get("Containers", 0) == 0
    )
    reclaimable_mb = reclaimable / (1024 * 1024)
    findings.append(Finding(
        name="reclaimable images",
        status="warn" if reclaimable_mb > 500 else "ok",
        detail=f"{reclaimable_mb:.0f} MB unused",
    ))

    unhealthy = [
        c.name for c in client.containers.list()
        if c.attrs.get("State", {}).get("Health", {}).get("Status") == "unhealthy"
    ]
    findings.append(Finding(
        name="unhealthy containers",
        status="error" if unhealthy else "ok",
        detail=", ".join(unhealthy) if unhealthy else "none",
    ))

    return findings


def build_report() -> dict:
    """Full findings plus a short list of actionable recommendations."""
    findings = run_doctor()
    recommendations = []

    for f in findings:
        if f.name == "daemon" and f.status == "error":
            recommendations.append("Start the Docker daemon and retry.")
        elif f.name == "reclaimable images" and f.status == "warn":
            recommendations.append("Run `docker system prune` to reclaim disk space.")
        elif f.name == "unhealthy containers" and f.status == "error":
            recommendations.append(f"Investigate unhealthy containers: {f.detail}")

    return {
        "findings": [f.__dict__ for f in findings],
        "recommendations": recommendations,
    }
