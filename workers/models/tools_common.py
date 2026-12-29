"""Trusted host-side helpers. The vendor files are never imported on the host."""
import hashlib
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KINDS = ("comfy", "voicebox", "ace")
BASE = ["docker", "--host=unix:///var/run/docker.sock"]
ENV = {k:v for k,v in os.environ.items() if k not in (
    "DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_TLS", "DOCKER_TLS_VERIFY", "DOCKER_CERT_PATH"
)}
FILES = ("vendor.py.txt", "task.py", "LICENSE", "sources.json", "wheels.json")


def fingerprint(kind):
    sha = hashlib.sha256()
    for path in [ROOT/"Dockerfile", ROOT/"build.py", ROOT/"tools_common.py", *(ROOT/kind/f for f in FILES)]:
        sha.update(path.name.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
    return sha.hexdigest()


def tag(kind):
    return f"prism-{kind}:1"
