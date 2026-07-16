"""Thin wrapper around the Docker SDK with a friendly unavailable error."""

from __future__ import annotations

import docker
from docker.errors import DockerException


class DockerUnavailable(Exception):
    """Raised when the Docker daemon can't be reached or a resource is missing."""


def get_client() -> docker.DockerClient:
    try:
        client = docker.from_env()
        client.ping()
    except DockerException as exc:
        raise DockerUnavailable(str(exc)) from exc
    return client
