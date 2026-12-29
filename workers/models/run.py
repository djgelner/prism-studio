"""Run one pinned source subset. Do not trust Docker images from other publishers."""
import json
import subprocess
import sys
import uuid
from tools_common import BASE, ENV, KINDS, fingerprint, tag

FLAGS = [
    "--pull=never", "--rm", "--interactive", "--network=none", "--read-only",
    "--cap-drop=ALL", "--security-opt=no-new-privileges:true", "--user=65532:65532",
    "--tmpfs=/tmp:rw,nosuid,noexec,nodev,size=32m,mode=1777",
    "--pids-limit=64", "--cpus=1", "--memory=1536m", "--memory-swap=1536m",
    "--ulimit=nofile=128:128", "--ulimit=core=0:0",
    *[f"--env={key}=" for key in ("HTTP_PROXY","HTTPS_PROXY","ALL_PROXY","FTP_PROXY","NO_PROXY",
                                  "http_proxy","https_proxy","all_proxy","ftp_proxy","no_proxy")],
]


def inspect(kind):
    if kind not in KINDS:
        raise ValueError("Expected comfy, voicebox or ace")
    result = subprocess.run([*BASE, "image","inspect",tag(kind)], capture_output=True,
                            env=ENV, timeout=10)
    if result.returncode:
        raise ValueError(f"Local image {tag(kind)} unavailable. Check Docker and run workers/models/build.py {kind}.")
    image, = json.loads(result.stdout)
    if image["Config"]["Labels"].get("org.prism.sources") != fingerprint(kind):
        raise ValueError(f"Rebuild {tag(kind)} to match this source tree.")
    return image["Id"]


def run(kind, args):
    image = inspect(kind)
    name = "prism-" + kind + "-" + uuid.uuid4().hex
    command = [*BASE, "run", *FLAGS, "--name", name, image, *args]
    try:
        return subprocess.run(command, env=ENV, timeout=75).returncode
    except (KeyboardInterrupt,subprocess.TimeoutExpired):
        subprocess.run([*BASE,"stop","--time","0",name], env=ENV, timeout=10,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raise ValueError("Worker interrupted or exceeded 75 seconds") from None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 workers/models/run.py {comfy|voicebox|ace} [options] < input > output")
    try:
        sys.exit(run(sys.argv[1],sys.argv[2:]))
    except (ValueError,OSError,subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc))
