"""Get a private, authenticated Debian FFmpeg runtime without changing /usr."""
import datetime as dt
import email.utils
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess as sp
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
STATE = ROOT / '.runtime'
BASE = 'https://deb.debian.org/debian-security/'
INDEX = 'dists/trixie-security/'
LIBS = {'libavcodec61':'libavcodec.so.61', 'libavdevice61':'libavdevice.so.61',
        'libavformat61':'libavformat.so.61','libavfilter10':'libavfilter.so.10',
        'libavutil59':'libavutil.so.59','libpostproc58':'libpostproc.so.58',
        'libswresample5':'libswresample.so.5','libswscale8':'libswscale.so.8'}
PROGRAMS = ('ffmpeg','ffprobe')
digest = lambda data: hashlib.sha256(data).hexdigest()

def get(path, maximum, expected=None):
    if not re.fullmatch(r'[A-Za-z0-9.+_~/-]+',path) or '..' in path:
        raise ValueError('Invalid package path')
    block = sp.check_output(['curl','--fail','--silent','--show-error','--retry','2',
       '--max-time','70','--max-filesize',str(maximum),BASE+path])
    if expected and digest(block)!=expected:
        raise ValueError('Signed package or index hash mismatch. Run update again for a new snapshot.')
    return block

def fields(text):
    return dict(x.split(': ',1) for x in text.splitlines() if ': ' in x and not x.startswith(' '))

def update():
    if platform.machine()!='x86_64' or platform.freedesktop_os_release().get('VERSION_CODENAME')!='trixie':
        raise RuntimeError('The private bundle targets Debian 13 amd64. Use your OS security updates on other platforms.')
    STATE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STATE) as td:
        stage = Path(td)
        signed = get(INDEX+'InRelease',1024**2)
        (stage/'InRelease').write_bytes(signed)
        verified=stage/'Release'
        sp.run(['sqv','--keyring','/usr/share/keyrings/debian-archive-keyring.gpg','--output',str(verified),
                '--cleartext',str(stage/'InRelease')],check=True)
        text=verified.read_text()
        meta=fields(text)
        if meta['Codename']!='trixie-security' or email.utils.parsedate_to_datetime(meta['Valid-Until'])<=dt.datetime.now(dt.timezone.utc):
            raise RuntimeError('Unexpected or expired Debian security manifest')
        index_hash=re.search(r'^\s*([a-f0-9]{64})\s+\d+\s+main/binary-amd64/Packages.xz$',text,re.M)[1]
        index=get(INDEX+'main/binary-amd64/Packages.xz',16*1024**2,index_hash)
        entries=[fields(rec) for rec in lzma.decompress(index).decode().split('\n\n')]
        rows={rec['Package']:rec for rec in entries if rec.get('Package') in {'ffmpeg',*LIBS}}
        version=rows['ffmpeg']['Version']
        sp.run(['dpkg','--compare-versions',version,'ge','7:7.1.6-0+deb13u1'],check=True)
        if (STATE/'media.json').exists():
            previous=json.loads((STATE/'media.json').read_text())['version']
            sp.run(['dpkg','--compare-versions',version,'ge',previous],check=True)
        report=dict(version=version,manifest_url=BASE+INDEX+'InRelease',release_date=meta['Date'],
                    release_sha256=digest(signed),index_sha256=index_hash,packages={},files={})
        folder=stage/'bundle'
        folder.mkdir()
        for name in ['ffmpeg',*LIBS]:
            entry=rows[name]
            if entry['Version']!=version or entry['Architecture']!='amd64':
                raise ValueError('Mismatched library set')
            print(name,version,flush=True)
            payload=get(entry['Filename'],24000000,entry['SHA256'])
            archive=stage/'archive.deb'
            archive.write_bytes(payload)
            report['packages'][name]={'url':BASE+entry['Filename'],'sha256':digest(payload)}
            with tarfile.open(fileobj=io.BytesIO(sp.check_output(['dpkg-deb','--fsys-tarfile',archive]))) as files:
                for member in files:
                    if not member.isfile():continue
                    path=member.name.removeprefix('./')
                    if name=='ffmpeg' and path in ['usr/bin/'+p for p in PROGRAMS]:
                        target=Path(path).name
                    elif name in LIBS and path.startswith('usr/lib/x86_64-linux-gnu/'+LIBS[name]+'.'):
                        target=LIBS[name]
                    else:continue
                    data=files.extractfile(member).read()
                    if not data.startswith(b'\x7fELF') or target in report['files']:raise ValueError('Unexpected binary')
                    (folder/target).write_bytes(data)
                    (folder/target).chmod(0o500 if name=='ffmpeg' else 0o400)
                    report['files'][target]=digest(data)
        verify(folder,report)
        for name in PROGRAMS:
            ver=sp.check_output(invocation(folder,name)+['-version'],text=True)
            if version.split(':')[-1] not in ver.splitlines()[0]:raise ValueError('Wrong FFmpeg version')
        deps=sp.check_output(['ldd',str(folder/'ffmpeg')],env={'LD_LIBRARY_PATH':str(folder),'PATH':'/usr/bin:/bin'},text=True)
        for lib in LIBS.values():
            if f'{lib} => {folder}/{lib} ' not in deps:raise ValueError('Mismatched '+lib)
        tag='ffmpeg-'+digest(json.dumps(report['files'],sort_keys=True).encode())[:20]
        if not (STATE/tag).exists():folder.rename(STATE/tag)
        verify(STATE/tag,report)
        report['folder']=tag
        pending=stage/'current.json'
        pending.write_text(json.dumps(report,indent=2)+'\n')
        os.replace(pending,STATE/'media.json')
        print('Active Prism runtime',version)

def verify(folder,report):
    needed=set(PROGRAMS)|set(LIBS.values())
    if folder.is_symlink() or {p.name for p in folder.iterdir()}!=needed:raise ValueError('Invalid FFmpeg directory')
    for name in needed:
        p=folder/name
        if p.is_symlink() or digest(p.read_bytes())!=report['files'][name]:
            raise ValueError('FFmpeg integrity mismatch. Reinstall from a clean directory.')

def invocation(folder,program):
    return ['/lib64/ld-linux-x86-64.so.2','--library-path',str(folder),str(folder/program)]

def command(program):
    if program not in PROGRAMS:raise ValueError('Unknown program')
    if (STATE/'media.json').is_file():
        report=json.loads((STATE/'media.json').read_text())
        if not re.fullmatch(r'ffmpeg-[0-9a-f]{20}',report['folder']):raise ValueError('Invalid runtime location')
        folder=STATE/report['folder']
        verify(folder,report)
        return invocation(folder,program)
    path=shutil.which(program)
    if path:
        banner=sp.check_output([path,'-version'],text=True).splitlines()[0]
        m=re.search(r'version n?(\d+)\.(\d+)(?:\.(\d+))?',banner)
        if m and tuple(int(x or 0) for x in m.groups()) >= (7,1,6):return [path]
    raise RuntimeError('Use python3 toolchain.py update on Debian 13 amd64, or install a current patched FFmpeg and ffprobe on PATH.')

if __name__=='__main__':
    if sys.argv[1:]==['update']:update()
    elif sys.argv[1:2] and sys.argv[1] in PROGRAMS:
        cmd=command(sys.argv[1]);os.execv(cmd[0],cmd+sys.argv[2:])
    else:
        for p in PROGRAMS:print(sp.check_output([*command(p),'-version'],text=True).splitlines()[0])
