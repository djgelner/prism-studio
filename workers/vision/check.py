"""Black-box checks for the two vision images. Only local, data-only inputs."""
from pathlib import Path
import hashlib
import json
import math
import os
import struct
import subprocess
import tempfile
import zlib
import sys

ROOT = Path(__file__).resolve().parent
DOCKER = ["docker", "--host=unix:///var/run/docker.sock"]
ENV = {k: v for k, v in os.environ.items() if k not in (
    "DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_TLS", "DOCKER_TLS_VERIFY", "DOCKER_CERT_PATH")}
PROXIES = ("ALL_PROXY", "NO_PROXY", "HTTP_PROXY", "HTTPS_PROXY", "FTP_PROXY")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def identify(name):
    info = json.loads(subprocess.check_output(
        [*DOCKER, "image", "inspect", f"prism-{name}:1"], env=ENV))[0]
    assert not info["Config"].get("Volumes")
    assert info["Config"]["User"] == "65534:65534"
    return info["Id"]


def run(name, data, error=None):
    cmd = [*DOCKER, "run", "-i", "--rm", "--pull=never", "--network=none", "--read-only",
           "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=1000:1000",
           "--cpus=1", "--memory=1024m", "--memory-swap=1024m", "--pids-limit=64",
           "--tmpfs=/tmp:rw,nodev,noexec,nosuid,size=96m,mode=1777", "--log-driver=none"]
    for key in PROXIES:
        cmd.extend(["-e", key + "=", "-e", key.lower() + "="])
    result = subprocess.run([*cmd, images[name]], env=ENV, input=data, capture_output=True, timeout=90)
    if error:
        assert result.returncode and error in result.stderr and not result.stdout, result.stderr
        return
    assert result.returncode == 0, result.stderr
    return result.stdout


def rose(n, t):
    theta = math.pi * t
    radius = math.cos(n * theta)
    return radius * math.cos(theta), radius * math.sin(theta)


def check_manim():
    complete = run("manim", b'{"format":"points","petals":5}')
    points = json.loads(complete)["points"]
    assert len(points) == 3073 and points[0] == points[-1]
    max_error = max(math.dist(p, rose(5, i / 3072)) for i, p in enumerate(points))
    assert max_error < 1e-6
    partial = json.loads(run("manim", b'{"format":"points","phase":0.3,"petals":19}'))["points"]
    assert len(partial) < len(points)
    t = 0.3
    partial_error = math.dist(partial[-1], rose(19, 6*t**5 - 15*t**4 + 10*t**3))
    assert partial_error < 1e-5
    png = run("manim", b"")
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    width, height, depth, color = struct.unpack(">IIBB", png[16:26])
    assert (width, height, depth, color) == (1280, 720, 8, 6)
    assert png[37:41] == b"IDAT"
    pixels = zlib.decompress(png[41:41+int.from_bytes(png[33:37], "big")])
    assert len(pixels) == height * (4 * width + 1)
    opaque = sum(pixels[y*(4*width+1)+4:(y+1)*(4*width+1):4].count(255) for y in range(height))
    assert 4000 <= opaque <= 100000
    run("manim", b'{"petals":4}', b"odd integer")
    run("manim", b'{"phase":1.2}', b"phase must")
    run("manim", b" " * 4097, b"4096 bytes")
    return dict(geometry_sha256=sha(complete), png_sha256=sha(png), points=len(points),
                max_coordinate_distance=max_error, partial_endpoint_distance=partial_error,
                png_opaque_pixels=opaque, rejected=["even petals", "phase > 1", "4097 bytes"])


def check_rea():
    # A known edit timeline independent of the detector under test.
    with tempfile.TemporaryDirectory(dir=ROOT / "work") as tmp:
        sample = Path(tmp) / "cuts.mp4"
        cmd = [sys.executable, str(ROOT.parents[1] / "toolchain.py"), "ffmpeg", "-nostdin", "-v", "error"]
        for color in ["red", "blue", "yellow"]:
            cmd.extend(["-f", "lavfi", "-i", f"color={color}:s=320x180:r=24:d=1"])
        subprocess.run([*cmd, "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-threads", "1",
                        "-movflags", "+faststart", str(sample)], check=True)
        clip = sample.read_bytes()
    output = run("rea", clip)
    data = json.loads(output)
    assert (data["frames"], data["fps"], data["duration"]) == (72, 24, 3)
    assert [(s["start"], s["end"]) for s in data["shots"]] == [(0, 1), (1, 2), (2, 3)]
    run("rea", b"invalid", b"Expected one MP4")
    run("rea", bytes(64 * 1024**2 + 1), b"64 MiB")
    return dict(fixture_sha256=sha(clip), cuts_sha256=sha(output), frames=data["frames"],
                start_frames=[s["start_frame"] for s in data["shots"]],
                rejected=["invalid header", "64 MiB plus one byte"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run checks without Python optimization")
    (ROOT / "work").mkdir(exist_ok=True)
    images = {name: identify(name) for name in ("rea", "manim")}
    receipt = {"images": images, "manim": check_manim(), "rea": check_rea()}
    inputs = [p for name in images for p in (ROOT / name).rglob("*") if p.is_file()]
    inputs += [ROOT / name for name in ("Dockerfile", "build.py", "check.py")]
    receipt["inputs"] = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in sorted(inputs)}
    receipt["status"] = "PASS"
    print(json.dumps(receipt, indent=2))
