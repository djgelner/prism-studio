"""Isolated offline operations for Prism. Container input and output cross only via stdio."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess as sp
import sys
from toolchain import ROOT, STATE, command

SOCKET='unix:///var/run/docker.sock'
ENGINE=['docker','--host='+SOCKET]
ENV={k:v for k,v in os.environ.items() if k not in ('DOCKER_HOST','DOCKER_CONTEXT','DOCKER_TLS','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH')}
LOCK=STATE/'workers.json'
NAMES=('rea','manim','comfy','voicebox','ace','remotion')
# All inputs are files or pure data. The CLI never forwards Docker options from a brief.
SIZES=dict(rea=64,manim=1,comfy=16,voicebox=32,ace=1,remotion=1)
def sha(data):return hashlib.sha256(data).hexdigest()
def tag(name):return f'prism-{name}:1'
def image(name):
    row=json.loads(sp.check_output(ENGINE+['image','inspect',tag(name)],env=ENV))[0]
    if row['Config'].get('Volumes'):raise RuntimeError('Unexpected volume declarations for '+name)
    return row['Id']
def pins():
    return json.loads(LOCK.read_text()) if LOCK.exists() else {}
def arm():
    # Call only after reviewing the local build receipts.
    ids={name:image(name) for name in NAMES}
    if len(set(ids.values()))!=6:raise RuntimeError('Expected six different local images')
    STATE.mkdir(exist_ok=True)
    LOCK.write_text(json.dumps(ids,indent=2)+'\n')
    print(LOCK.read_text())
def run(name,payload,*,params=(),probe=False):
    if name not in NAMES:raise ValueError('Unsupported component')
    if len(payload)>SIZES[name]*1024**2: raise ValueError(f'{name} input exceeds {SIZES[name]} MiB')
    ident=pins().get(name)
    if not ident or image(name)!=ident:raise RuntimeError('Missing or changed image for '+name+'. Review the build and pin the six images.')
    mem={'comfy':2048,'rea':1280}.get(name,640)
    cname='prism-job-'+secrets.token_hex(8)
    opts=['--rm','--pull=never','--name',cname,'--network=none','--read-only','--cap-drop=ALL',
          '--security-opt=no-new-privileges','--user=1000:1000','--pids-limit=96','--cpus=2',
          '--memory='+str(mem)+'m','--memory-swap='+str(mem)+'m','--log-driver=none',
          '--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=192m,mode=1777','--ulimit','fsize=134217728:134217728']
    for k in ['HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','FTP_PROXY']:
        opts.extend(['-e',k+'=','-e',k.lower()+'='])
    if probe:opts+=['--entrypoint=/bin/sh']
    try:
        res=sp.run(ENGINE+['run','-i',*opts,ident,*params],env=ENV,input=payload,stdout=sp.PIPE,stderr=sp.PIPE,timeout=100)
    except sp.TimeoutExpired:
        sp.run(ENGINE+['container','kill',cname],env=ENV,stderr=sp.DEVNULL,stdout=sp.DEVNULL,timeout=10)
        raise RuntimeError(name+' exceeded the time budget')
    if res.returncode:raise RuntimeError(name+' failed. '+res.stderr.decode(errors='replace')[-600:])
    if not 0<len(res.stdout)<=48*1024**2:raise RuntimeError(name+' returned no output or too much data')
    return res.stdout

def audit():
    result={}
    for name in NAMES:
        report=run(name,b'''set -eu
test "$(id -u)" = 1000
test ! -e /workspace
test ! -e /var/run/docker.sock
test "$(ls /sys/class/net)" = lo
test -z "$HTTP_PROXY$HTTPS_PROXY$http_proxy$https_proxy"
awk '$2=="/" && $4~/^ro,/ {ok=1} END {exit !ok}' /proc/mounts
grep -Eq '^CapEff:[[:space:]]+0+$' /proc/self/status
grep -Eq '^NoNewPrivs:[[:space:]]+1' /proc/self/status
test "$(cat /sys/fs/cgroup/pids.max)" = 96
test "$(cat /sys/fs/cgroup/memory.max)" != max
test "$(cat /sys/fs/cgroup/cpu.max)" = "200000 100000"
grep -Eq '^Seccomp:[[:space:]]+2$' /proc/self/status
awk '$2=="/tmp" && $3=="tmpfs" && $4~/noexec/ && $4~/nodev/ && $4~/nosuid/ {ok=1} END {exit !ok}' /proc/mounts
echo user=$(id -u) network=$(ls /sys/class/net) pids=$(cat /sys/fs/cgroup/pids.max) memory=$(cat /sys/fs/cgroup/memory.max) cpu=$(cat /sys/fs/cgroup/cpu.max)
''',probe=True)
        result[name]=dict(image=pins()[name],limits=report.decode().strip(),checks='PASS')
    return result
def ask(name,obj):
    return json.loads(run(name,json.dumps(obj).encode()))
def geometry():
    points=ask('manim',{'format':'points','phase':1,'petals':5})['points']
    track=ask('remotion',{'frames':96,'fps':24,'title':'In Bloom'})['track']
    if len(points)<1000 or len(track)!=96:raise ValueError('Incomplete motion data')
    if not all(len(p)==2 and all(isinstance(x,(int,float)) and abs(x)<=1.001 for x in p) for p in points):raise ValueError('Invalid curve')
    keys=['x','y','scale','rotation','opacity']
    if not all(all(isinstance(f[k],(int,float)) and abs(f[k])<=500 for k in keys) for f in track):raise ValueError('Invalid motion')
    payload={'points':[[round(x,6) for x in p] for p in points],'motion':[[f[k] for k in keys] for f in track]}
    variants={}
    for n in [3,7,9]:
        curve=ask('manim',{'format':'points','phase':1,'petals':n})['points']
        if len(curve)!=len(points) or not all(len(p)==2 and all(type(x) in (int,float) and abs(x)<=1.001 for x in p) for p in curve):
            raise ValueError('Invalid alternate curve')
        variants[str(n)]=[[round(x,6) for x in p] for p in curve]
    payload['variants']=variants
    return ('export const bloomData='+json.dumps(payload,separators=(',',':'),allow_nan=False)+';\n').encode()
def extras(master,when,out):
    # Only for our own MP4 outputs. This host-side still is extracted by the patched decoder.
    if master.stat().st_size>SIZES['rea']*1024**2:raise ValueError('Use a screening copy of at most 64 MiB')
    mp4=master.read_bytes()
    if not 0<=when<3600:raise ValueError('Invalid poster time')
    report=json.loads(run('rea',mp4))
    poster=sp.check_output([*command('ffmpeg'),'-v','error','-nostdin','-protocol_whitelist','file','-ss',str(when),'-f','mov','-i',str(master.resolve()),'-frames:v','1','-f','image2pipe','-c:v','png','-'])
    card=run('comfy',poster,params=['24','bayer-4'])
    if not card.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('PNG output required')
    out.mkdir(parents=True,exist_ok=False)
    (out/'cuts.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    (out/'print.png').write_bytes(card)
    (out/'media.json').write_text(json.dumps(dict(input=sha(mp4),poster_time=when,poster=sha(poster),print=sha(card)),indent=2)+'\n')
    print(out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    cmd=p.add_subparsers(dest='action',required=True)
    cmd.add_parser('pin',help='Record image IDs after inspecting all six local builds')
    cmd.add_parser('audit',help='Confirm isolation and identity of all six images')
    cmd.add_parser('geometry',help='Write the four rose curves and title motion as a JS data module to stdout')
    for name in NAMES:
        sub=cmd.add_parser(name,help='Read stdin, write stdout. See WORKERS.md for the data format.')
        if name=='voicebox':sub.add_argument('mode',nargs='?',default='-20',help='inspect, trim or an RMS target from -48 to -6')
        if name=='comfy':
            sub.add_argument('colors',nargs='?',type=int,default=16,choices=range(2,257),metavar='COLORS')
            sub.add_argument('dither',nargs='?',default='bayer-4',choices=['none','floyd-steinberg','bayer-2','bayer-4','bayer-8','bayer-16'])
    cmd.add_parser('build',help='Build six reviewed images from source, pin them locally and check isolation')
    c=cmd.add_parser('extras',help='Generate cuts and a limited-palette print from a trusted Prism screening copy')
    c.add_argument('video',type=Path);c.add_argument('time',type=float);c.add_argument('folder',type=Path)
    a=p.parse_args()
    if a.action=='build':
        for area,args in [('vision',['both']),('motion',[]),('models',['all'])]:
            sp.run([sys.executable,'-I' if area=='vision' else '-B',str(ROOT/'workers'/area/'build.py'),*args],cwd=ROOT,check=True)
        arm()
        print(json.dumps(audit(),indent=2))
    elif a.action=='pin':arm()
    elif a.action=='audit':print(json.dumps(audit(),indent=2))
    elif a.action=='geometry':sys.stdout.buffer.write(geometry())
    elif a.action=='extras':extras(a.video,a.time,a.folder)
    else:
        params=[]
        if a.action=='voicebox':params=[a.mode]
        if a.action=='comfy':params=[str(a.colors),a.dither]
        sys.stdout.buffer.write(run(a.action,sys.stdin.buffer.read(SIZES[a.action]*1024**2+1),params=params))
if __name__=='__main__':
    try:main()
    except (sp.SubprocessError,RuntimeError,ValueError,OSError,KeyError) as e:sys.exit(str(e))
