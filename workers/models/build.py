"""Stage hash-locked wheels as data and build a single worker or all three."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from tools_common import ROOT, BASE, ENV, KINDS, FILES, fingerprint, tag


def valid(file, info):
    if not file.is_file() or file.stat().st_size != info["size"]:
        return False
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == info["sha256"]


def wheel(cache, info):
    url = urllib.parse.urlparse(info["url"])
    name = info["filename"]
    if (url.scheme != "https" or url.hostname not in {"files.pythonhosted.org", "download-r2.pytorch.org"}
            or Path(name).name != name or not name.endswith(".whl")):
        raise ValueError("Unexpected wheel origin or name")
    path = cache / name
    if valid(path, info):
        return path
    print("Fetching", name, flush=True)
    with urllib.request.urlopen(info["url"], timeout=90) as resp, tempfile.NamedTemporaryFile(dir=cache, delete=False) as out:
        pending = Path(out.name)
        while part := resp.read(1024**2):
            if out.tell() + len(part) > info["size"]:
                raise ValueError("Unexpected wheel size")
            out.write(part)
    if not valid(pending, info):
        raise ValueError(f"Wheel checksum failed for {name}")
    pending.replace(path)
    return path


def build(kind, context, cache):
    src = ROOT / kind
    info = json.loads((src / "sources.json").read_text())
    wheels = context / "wheels"
    wheels.mkdir()
    requirements = []
    for item in json.loads((src/"wheels.json").read_text()):
        shutil.copyfile(wheel(cache, item), wheels/item["filename"])
        requirements.append("{name}=={version} --hash=sha256:{sha256}".format(**item))
    (context/"requirements.txt").write_text("\n".join(requirements)+"\n")
    for file in FILES:
        if file != "wheels.json":
            shutil.copyfile(src / file, context / file.removesuffix(".txt"))
    shutil.copyfile(ROOT / "Dockerfile", context / "Dockerfile")
    subprocess.run([*BASE, "build", "--network=none", "--platform=linux/amd64",
                    "--build-arg", "SOURCE_SHA="+info["revision"],
                    "--build-arg", "PRISM_SHA="+fingerprint(kind), "-t", tag(kind), str(context)],
                   env={**ENV,"DOCKER_BUILDKIT":"1","BUILDX_CONFIG":str(cache.resolve()/"buildx")}, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=(*KINDS, "all"), nargs="?", default="all")
    parser.add_argument("--cache", type=Path, default=ROOT/".cache")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    for kind in KINDS if args.kind == "all" else [args.kind]:
        with tempfile.TemporaryDirectory(dir=args.cache) as tmp:
            build(kind, Path(tmp), args.cache)
