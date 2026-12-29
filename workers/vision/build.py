"""Prepare two small, independent Docker contexts from lockfiles and inert source snapshots."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ENV = {k: v for k, v in os.environ.items()
       if k not in ("DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_TLS", "DOCKER_TLS_VERIFY", "DOCKER_CERT_PATH")}
DOCKER = ["docker", "--host=unix:///var/run/docker.sock"]


def build(name, cache):
    src = ROOT / name
    ENV["BUILDX_CONFIG"] = str((cache / "buildx").resolve())
    with tempfile.TemporaryDirectory(dir=cache) as folder:
        ctx = Path(folder)
        wheels = ctx / "wheels"
        wheels.mkdir()
        shutil.copyfile(ROOT / "Dockerfile", ctx / "Dockerfile")
        requirements = src / "requirements.txt"
        shutil.copyfile(requirements, ctx / "requirements.txt")
        for record in json.loads((src / "sources.json").read_text()):
            code = (src / "vendor" / record["stored"]).read_bytes()
            if hashlib.sha256(code).hexdigest() != record["stored_sha256"]:
                raise SystemExit("Source mismatch in " + record["path"])
            dst = ctx / "app" / record["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(code)
        shutil.copyfile(src / "main.py", ctx / "app/main.py")
        if name == "rea":
            shutil.copyfile(src / "media.py", ctx / "app/rea_video/media.py")
        expected = {x.split("--hash=sha256:")[1] for x in requirements.read_text().splitlines() if x}
        cache_wheels = cache / "wheels"
        cache_wheels.mkdir(exist_ok=True)
        for w in cache_wheels.glob("*.whl"):
            if hashlib.sha256(w.read_bytes()).hexdigest() in expected:
                shutil.copyfile(w, wheels / w.name)
        if len(list(wheels.glob("*.whl"))) < len(expected):
            subprocess.run([sys.executable, "-I", "-m", "pip", "--disable-pip-version-check", "download",
                            "--only-binary=:all:", "--no-deps", "--no-cache-dir", "--require-hashes",
                            "--dest", str(wheels), "-r", str(requirements)], check=True)
        if {hashlib.sha256(w.read_bytes()).hexdigest() for w in wheels.iterdir()} != expected:
            raise SystemExit("Wheel lock mismatch")
        for w in wheels.iterdir():
            if not (cache_wheels / w.name).exists():
                shutil.copyfile(w, cache_wheels / w.name)
        for entry in (ctx / "app").rglob("*"):
            entry.chmod(0o755 if entry.is_dir() else 0o644)
        (ctx / "app").chmod(0o755)
        tag = "prism-" + name + ":1"
        subprocess.run([*DOCKER, "build", "--network=none", "--pull=false", "--tag", tag, str(ctx)],
                       env=ENV, check=True)
        subprocess.run([*DOCKER, "image", "inspect", "--format", "{{.Id}}", tag], env=ENV, check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name", choices=["rea", "manim", "both"], default="both", nargs="?")
    cli.add_argument("--cache", type=Path, default=ROOT / "work")
    args = cli.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    for worker in (["manim", "rea"] if args.name == "both" else [args.name]):
        build(worker, args.cache)
