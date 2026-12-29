"""Read the kernel-enforced limits inside each image with a fixed environment probe."""
import hashlib
import json
from pathlib import Path
import subprocess

from run import BASE, ENV, FLAGS, KINDS, inspect

PROBE = """
import os, json
from pathlib import Path

status = dict(s.split(':',1) for s in Path('/proc/self/status').read_text().splitlines() if ':' in s)
limits = {key: (Path('/sys/fs/cgroup') / key).read_text().strip()
          for key in ('memory.max','cpu.max','pids.max')}
values = dict(cgroup=limits, uid=os.geteuid(), cap_eff=status['CapEff'].strip(),
              no_new_privs=status['NoNewPrivs'].strip(), seccomp=status['Seccomp'].strip(),
              interfaces=sorted(os.listdir('/sys/class/net')),
              readonly=bool(os.statvfs('/').f_flag & os.ST_RDONLY),
              proxy_keys=[k for k in os.environ if 'PROXY' in k.upper()])
print(json.dumps(values))
"""
EXPECTED = {"cgroup": {"memory.max": "1610612736", "cpu.max": "100000 100000", "pids.max": "64"},
            "uid": 65532, "cap_eff":"0000000000000000", "no_new_privs":"1", "seccomp":"2",
            "interfaces":["lo"],"readonly":True,"proxy_keys":[]}

if __name__ == "__main__":
    proof = {"probe_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             "runner_sha256":hashlib.sha256(Path(__file__).with_name("run.py").read_bytes()).hexdigest(),
             "scope":"Linux cgroup v2, same run flags with a fixed local Python probe in place of each task.",
             "results":{}}
    for kind in KINDS:
        image = inspect(kind)
        result = subprocess.run([*BASE,"run",*FLAGS,"--entrypoint=/usr/bin/env",image,
                                 "-i","/usr/local/bin/python","-IB","-c",PROBE],
                                check=True,timeout=30,capture_output=True,env=ENV)
        found = json.loads(result.stdout)
        if found != EXPECTED:
            raise SystemExit(f"{kind} isolation differs from the managed build. {found}")
        proof["results"][kind] = {"image":image,"observed":found,"result":"PASS"}
    print(json.dumps(proof,indent=2))
