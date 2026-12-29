"""Check real worker IO, malformed input failures and the live Docker configuration."""
import hashlib
import io
import json
import math
import pathlib
import struct
import subprocess
import sys
import time
import uuid
import wave

from PIL import Image

from run import BASE, ENV, FLAGS, inspect
from tools_common import ROOT, KINDS, fingerprint, tag


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def test(kind, args, payload, ok=True):
    cmd = [sys.executable, "-B", str(ROOT / "run.py"),kind,*args]
    result = subprocess.run(cmd,input=payload,capture_output=True,timeout=100)
    check((result.returncode == 0) == ok, str((kind, args, result.returncode, result.stderr[:500])))
    if not ok:
        check(result.returncode == 1 and b"rejected" in result.stderr and not result.stdout,
              "Unexpected worker error, expected clean rejection")
    report[kind]["tests"].append({"args":args,"exit":result.returncode,
        "stdin_sha256":sha(payload),"stdout_sha256":sha(result.stdout),"stdout_bytes":len(result.stdout)})
    return result.stdout


def isolation(kind):
    # Hold stdin open until the worker starts. Inspect that same container by unique name.
    name="prism-test-"+uuid.uuid4().hex
    p = subprocess.Popen([*BASE, "run", *FLAGS, "--name", name, inspect(kind)], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=ENV)
    try:
        for _ in range(100):
            probe=subprocess.run([*BASE,"inspect",name],env=ENV,capture_output=True,timeout=6)
            if not probe.returncode:
                info, = json.loads(probe.stdout)
                if info["State"]["Running"]:
                    break
            time.sleep(.15)
        else:
            raise RuntimeError("Worker did not start")
        host=info["HostConfig"]
        check(host["NetworkMode"] == "none" and host["ReadonlyRootfs"] and not host["Privileged"], "isolation")
        check(host["CapDrop"] == ["ALL"] and any("no-new-privileges" in val for val in host["SecurityOpt"]), "capabilities")
        check(not info["Mounts"] and not host["PortBindings"] and not host["Devices"], "extra access")
        check(host["PidsLimit"]==64 and host["NanoCpus"]==1_000_000_000 and host["Memory"]==1536*1024**2, "budgets")
        check(info["Config"]["User"]=="65532:65532" and info["Config"]["Entrypoint"][:2]==["/usr/bin/env","-i"],"user or environment")
        check(all(e.endswith("=") for e in info["Config"]["Env"] if "PROXY=" in e.upper()), "proxy")
        check("noexec" in host["Tmpfs"]["/tmp"], "temp")
        return {"id":info["Image"],"user":info["Config"]["User"],"entrypoint":info["Config"]["Entrypoint"],
                "settings":{k:host[k] for k in ("NetworkMode","ReadonlyRootfs","Privileged","CapDrop",
                            "SecurityOpt","PidsLimit","NanoCpus","Memory","MemorySwap","Tmpfs","PortBindings","Devices")}}
    finally:
        p.communicate(input=b"", timeout=60)


def check_png():
    im=Image.new("RGBA",(160,96))
    im.putdata([(x,y*2,(x*3+y)%256,(x+y)%256) for y in range(96) for x in range(160)])
    stream=io.BytesIO()
    im.save(stream, "PNG")
    data=stream.getvalue()
    for args,size in [([],16),(["8","floyd-steinberg"],8)]:
        out=test("comfy",args,data)
        with Image.open(io.BytesIO(out)) as result:
            check(result.format=="PNG" and result.size==im.size, "PNG format")
            check(result.getchannel("A").tobytes() == im.getchannel("A").tobytes(),"alpha")
            count=len(result.convert("RGB").getcolors(256))
            check(2 <= count <= size, "palette")
            report["comfy"]["tests"][-1].update({"rgb_colors":count,"size":im.size,"alpha_preserved":True})
    test("comfy",["257"],data,False)
    test("comfy",[],b"bad",False)


def wav(samples,channels=1):
    stream=io.BytesIO()
    with wave.open(stream,"wb") as f:
        f.setparams((channels,2,8000,0,"NONE",""))
        f.writeframes(struct.pack("<"+"h"*len(samples),*samples))
    return stream.getvalue()


def check_audio():
    stereo=wav([2000,-1000]*8000,2)
    output=test("voicebox",[],stereo)
    with wave.open(io.BytesIO(output),"rb") as f:
        check((f.getframerate(),f.getnchannels(),f.getnframes(),f.getsampwidth())==(8000,2,8000,2),"WAV format")
        frames=struct.unpack("<16000h",f.readframes(8000))
        rms=math.sqrt(sum(x*x for x in frames)/len(frames))/32768
        check(abs(rms-.1)<.0001,"RMS")
        report["voicebox"]["tests"][-1].update({"rms":rms,"channels":2,"samples_per_channel":8000})
    mono=wav([1000]*8000+[0]*80000+[2000]*16000+[0]*8000)
    info=json.loads(test("voicebox",["inspect"],mono))
    check(info["internal_gap_2s"] and info["suggested_cut_seconds"],"quiet cuts")
    report["voicebox"]["tests"][-1]["analysis"]=info
    trimmed=test("voicebox",["trim"],mono)
    with wave.open(io.BytesIO(trimmed),"rb") as f:
        check(13*8000 <= f.getnframes()<14*8000, "trim should preserve internal silence")
        report["voicebox"]["tests"][-1]["trimmed_samples"]=f.getnframes()
    test("voicebox",["-2"],stereo,False)
    test("voicebox",[],b"bad",False)


def check_ace():
    for seconds in [0.1,12,240]:
        settings=json.loads(test("ace",[],json.dumps({"audio_duration":seconds}).encode()))
        check(settings["valid"] and not settings["audio_generated"], "settings")
        check(settings["latent_frames"]==int(seconds*44100/4096),"frame count")
        report["ace"]["tests"][-1]["validation"]=settings
    for invalid in [b'{"audio_duration":241}',b'{"audio_duration":10,"share":true}',
                    b'{"audio_duration":2,"audio_duration":12}',b'{"audio_duration":NaN}',b'bad']:
        test("ace",[],invalid,False)


report={}
for worker, checker in (("ace",check_ace),("voicebox",check_audio),("comfy",check_png)):
    report[worker]={"tag":tag(worker),"source_signature":fingerprint(worker),"docker":isolation(worker),"tests":[]}
    checker()
    print(worker, "PASS",len(report[worker]["tests"]),flush=True,file=sys.stderr)
print(json.dumps({"format":1,"status":"PASS","source_checksums":{name:sha((ROOT/name).read_bytes()) for name in ("run.py","verify.py")},"workers":report},indent=2))
