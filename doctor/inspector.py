"""Inspect a single container and produce diagnostic findings."""

from __future__ import annotations

from docker.errors import NotFound

from .docker import DockerUnavailable, get_client
from .utils import Finding


def inspect_container(name: str) -> list[Finding]:
    client = get_client()
    try:
        container = client.containers.get(name)
    except NotFound as exc:
        raise DockerUnavailable(f"no container named '{name}'") from exc

    state = container.attrs.get("State", {})
    findings: list[Finding] = []

    status = state.get("Status", "unknown")
    findings.append(Finding(name="status", status="ok" if status == "running" else "warn", detail=status))

    if status != "running":
        exit_code = state.get("ExitCode", 0)
        findings.append(Finding(
            name="exit code",
            status="ok" if exit_code == 0 else "error",
            detail=str(exit_code),
        ))

    if state.get("OOMKilled"):
        findings.append(Finding(name="oom", status="error", detail="container was killed by the OOM killer"))

    restart_count = container.attrs.get("RestartCount", 0)
    findings.append(Finding(
        name="restarts",
        status="warn" if restart_count > 3 else "ok",
        detail=str(restart_count),
    ))

    health = state.get("Health", {}).get("Status")
    if health:
        findings.append(Finding(name="health", status="ok" if health == "healthy" else "warn", detail=health))

    return findings
