"""Check running isolation policy and title motion as an independent JSON consumer."""
from pathlib import Path
import json, hashlib, math, subprocess, time

root = Path(__file__).resolve().parent
launch = ["/bin/sh", str(root / "run.sh")]
engine = ["docker", "--host=unix:///var/run/docker.sock"]

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def query(args):
    return subprocess.check_output(engine+args, text=True, timeout=12).strip()

def containers():
    return set(query(["ps","--filter","ancestor=prism-remotion:1","-q"]).splitlines())

def check_isolation():
    existing = containers()
    with subprocess.Popen(launch, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
        try:
            for _ in range(80):
                ours = containers()-existing
                if ours: break
                time.sleep(.1)
            assert len(ours)==1, "Run the check without concurrent title jobs"
            info = json.loads(query(["inspect", ours.pop()]))[0]
            host = info["HostConfig"]
            cfg = info["Config"]
            assert cfg["User"] == "1000:1000"
            assert host["NetworkMode"] == "none" and host["ReadonlyRootfs"]
            assert not host["Privileged"] and "ALL" in host["CapDrop"] and not host["CapAdd"]
            assert any("no-new-privileges" in f for f in host["SecurityOpt"])
            assert host["PidsLimit"]==32 and host["Memory"]==256*1024**2 and host["NanoCpus"]==10**9
            assert not host["Binds"] and not host["PortBindings"]
            assert "/tmp" in host["Tmpfs"] and "noexec" in host["Tmpfs"]["/tmp"]
            assert not any(v.partition("=")[2] for v in cfg["Env"] if v.partition("=")[0].lower().endswith("_proxy"))
            print("Docker settings checked for",info["Image"])
        finally:
            first,err = p.communicate(input=b"{}",timeout=15)
        assert p.returncode==0,err
    return first

def run(payload,expected=0):
    r = subprocess.run(launch,input=payload,capture_output=True,timeout=20)
    assert r.returncode==expected,(r.returncode,r.stderr)
    if expected:
        assert r.stderr and not r.stdout
    return r.stdout

def check_track(raw, count, fps, title):
    track = json.loads(raw)
    assert (track["frames"],track["fps"],track["title"])==(count,fps,title)
    points=track["track"]
    assert len(points)==count
    for i, pt in enumerate(points):
        assert pt["frame"]==i and all(map(math.isfinite,pt.values()))
        assert 0<=pt["opacity"]<=1 and 0<=pt["transition"]<=1
        if i: assert pt["transition"]>=points[i-1]["transition"]
    assert points[0]["opacity"]==points[-1]["opacity"]==0
    assert points[count//2]["opacity"]==1 and points[count//2]["scale"]==1
    assert points[count*3//4]["transition"]==0 and points[-1]["transition"]==1
    print(count,"frames at",fps,"fps",sha(raw))

if __name__=="__main__":
    first=check_isolation()
    assert first==run(b"{}")
    check_track(first,96,24,"LIGHT YEARS")
    assert max(pt["scale"] for pt in json.loads(first)["track"][:32])>1
    for frames,fps,title in [(12,12,"Sunrise"),(1800,60,"X"*80),(216,30,"New title")]:
        check_track(run(json.dumps(dict(frames=frames,fps=fps,title=title)).encode()),frames,fps,title)
    for bad in (b'{', b'{"file":"a"}', b'{"fps":61}', b'{"frames":1801}', b'{"title":" "}', b' '*4097):
        run(bad,2)
    print("PASS. Repeated default, minimum, maximum, custom and six rejected inputs.")
    for name in ("Dockerfile","package.json","package-lock.json","build.py","motion.mjs","run.sh","test.py"):
        print(sha((root/name).read_bytes()), name)
