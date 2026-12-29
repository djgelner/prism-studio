"""Fetch only exact locked registry archives. Never extract or execute them on host."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.request

here = Path(__file__).resolve().parent
lock = json.loads((here / "package-lock.json").read_text())["packages"]
packages = {"react", "react-dom", "remotion", "scheduler"}
if set(lock) != {""} | {"node_modules/" + n for n in packages}:
    raise ValueError("Review new dependencies before updating")
env = os.environ.copy()
for key in ("DOCKER_HOST","DOCKER_CONTEXT","DOCKER_TLS","DOCKER_TLS_VERIFY","DOCKER_CERT_PATH"):
    env.pop(key, None)
docker = ["docker", "--host=unix:///var/run/docker.sock"]
with tempfile.TemporaryDirectory(dir=os.getenv('TMPDIR', here)) as td:
    env.setdefault("BUILDX_CONFIG", str(Path(td) / "buildx"))
    ctx = Path(td) / "context"
    ctx.mkdir()
    (ctx / "archives").mkdir()
    for name in ("Dockerfile", "package.json", "package-lock.json", "motion.mjs"):
        shutil.copyfile(here / name, ctx / name)
    for name in sorted(packages):
        spec = lock["node_modules/" + name]
        ver = spec["version"]
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", ver):
            raise ValueError("Expected numeric pinned package version")
        filename = f"{name}-{ver}.tgz"
        url = f"https://registry.npmjs.org/{name}/-/{filename}"
        if spec["resolved"] != url:
            raise ValueError("Unexpected package registry or path")
        with urllib.request.urlopen(url, timeout=45) as resp:
            data = resp.read(8 * 1024 * 1024)
        digest = "sha512-" + base64.b64encode(hashlib.sha512(data).digest()).decode()
        if digest != spec["integrity"]:
            raise ValueError(f"Digest mismatch for {name}")
        (ctx / "archives" / filename).write_bytes(data)
        print(filename, len(data), "bytes verified", flush=True)
    subprocess.run(docker + ["build", "--network=none", "-t", "prism-remotion:1", str(ctx)],
                   check=True, env=env)
