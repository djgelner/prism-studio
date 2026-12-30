"""Render a validated Prism brief. No project file or network URLs in recipes."""
import argparse, json, os, base64, subprocess, shutil, re, sys, time, hashlib
from pathlib import Path
from toolchain import command as media_command
from urllib.parse import urlsplit
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parent
SCENES={'umbra':(16,5),'nightpost':(16,1),'zest':(12,5),'bloom':(16,2),'sunwake':(24,1)}
def read_recipe(name):
    p=ROOT/'production'/f'{name}.json' if name in SCENES else Path(name)
    if p.stat().st_size>32768: raise ValueError('Brief exceeds 32 KiB')
    obj=json.loads(p.read_text())
    if type(obj)!=dict or type(obj.get('scene'))!=str:raise ValueError('Missing scene')
    scene=obj['scene']
    fields={'scene','title','accent','seed','lines'}
    if scene=='sunwake':
        fields.add('stage')
        if type(obj.get('stage'))!=int or obj['stage'] not in (1,2,3): raise ValueError('Bad course')
        if 'tape' in obj:
            fields.add('tape')
            runs=obj['tape']
            if type(runs)!=list or not 1<=len(runs)<=1440: raise ValueError('Invalid flight length')
            if any(type(pair)!=list or len(pair)!=2 or any(type(x)!=int for x in pair) or not 1<=pair[0]<=1440 or abs(pair[1])>100 for pair in runs):raise ValueError('Invalid steering commands')
            if sum(pair[0] for pair in runs)!=1440: raise ValueError('Expected 1440 flight ticks')
    if scene=='bloom':fields.add('petals')
    if set(obj)!=fields: raise ValueError('Use exactly the fields of a production brief')
    if type(scene)!=str or scene not in SCENES: raise ValueError('Unknown scene')
    if scene!='sunwake' and p.stat().st_size>8192:raise ValueError('Brief exceeds 8 KiB')
    if scene=='bloom' and (type(obj['petals'])!=int or obj['petals'] not in (3,5,7,9)): raise ValueError('Choose 3, 5, 7 or 9 petals')
    if type(obj['lines'])!=list or len(obj['lines'])!=SCENES[scene][1]: raise ValueError('Keep the original number of lines')
    if type(obj['seed'])!=int or not 0<=obj['seed']<=999999: raise ValueError('Seed must be an integer from 0 to 999999')
    if type(obj['accent'])!=str or not re.fullmatch(r'#[0-9a-fA-F]{6}',obj['accent']): raise ValueError('Color must use #RRGGBB')
    for v,n in zip([obj['title']]+obj['lines'],[8 if scene=='zest' else 26]+([18,6,6,12,12] if scene=='zest' else [56]*5)):
        if type(v)!=str or not 1<=len(v)<=n or not v.strip() or not v.isprintable(): raise ValueError(f'Use 1 to {n} printable characters for this field')
    return obj
def default_audio(recipe):
    name=recipe['scene']
    if name=='sunwake' and recipe['stage']!=1:
        name+='-'+str(recipe['stage'])
    return ROOT/'media'/(name+'.wav')

def files():
    out={'/':'<!doctype html><html><body style="margin:0"></body></html>'}
    for directory,files in [('src','*.js'),('media/fonts','*.woff2'),('node_modules/three/build','three.*js')]:
        for p in (ROOT/directory).glob(files):
            if directory.startswith('node_modules') and p.name not in ['three.core.js','three.module.js']: continue
            if not p.is_symlink(): out['/'+p.relative_to(ROOT).as_posix()]=p
    return out
def render(args, *, soundtrack=None):
    from playwright.sync_api import sync_playwright
    recipe=read_recipe(args.brief)
    scene=recipe['scene']
    duration=SCENES[scene][0]
    frame=args.still is not None
    if frame and not 0<=args.still<duration: raise ValueError('Frame lies outside this film')
    dest=Path(args.output or (scene+('-still.jpg' if frame else '-edit.mp4'))).resolve()
    if dest.suffix.lower()!=('.jpg' if frame else '.mp4'): raise ValueError('Use a .jpg for --still or .mp4 for video')
    if dest.exists(): raise FileExistsError(f'{dest.name} exists. Pick a fresh output name.')
    chrome=shutil.which('chromium') or shutil.which('google-chrome')
    if not chrome: raise RuntimeError('Install Chromium on PATH')
    assets=files()
    if '/node_modules/three/build/three.core.js' not in assets: raise RuntimeError('Run npm ci --ignore-scripts inside Prism first')
    with TemporaryDirectory(dir=dest.parent) as td,sync_playwright() as p:
        tmp=Path(td)/dest.name
        b=p.chromium.launch(executable_path=chrome,args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-background-networking'])
        page=b.new_page(service_workers='block')
        def route(req):
            u=urlsplit(req.request.url)
            if u.netloc!='studio.invalid' or u.path not in assets or u.scheme!='https':return req.abort()
            if u.path=='/':return req.fulfill(body=assets['/'],content_type='text/html')
            return req.fulfill(path=assets[u.path],content_type='text/javascript' if u.path.endswith('.js') else 'font/woff2')
        page.route('**/*',route)
        page.on('pageerror',lambda e:print(e,file=sys.stderr))
        page.on('console',lambda m: print(m.text,file=sys.stderr) if m.type=='error' else None)
        page.goto('https://studio.invalid/')
        page.evaluate("async ([brief,h])=>{window.job=await (await import('/src/renderer.js')).start(brief,h)}",[recipe,args.size])
        def grab(t): return base64.b64decode(page.evaluate("t=>job.paint(t).toDataURL('image/jpeg',0.965).split(',')[1]",t))
        if frame: tmp.write_bytes(grab(args.still))
        else:
            start=time.time()
            gain=5 if scene=='umbra' and soundtrack is None else 0
            score=soundtrack or default_audio(recipe)
            command=[*media_command('ffmpeg'),'-nostdin','-loglevel','error','-xerror','-protocol_whitelist','pipe','-framerate','24','-f','image2pipe','-c:v','mjpeg','-i','pipe:0','-protocol_whitelist','file','-f','wav','-i',str(score),'-t',str(duration),'-af',f'volume={gain}dB,afade=t=in:d=0.015,afade=t=out:st={duration-.35}:d=0.35,aresample=48000','-c:a','aac','-b:a','192k','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-crf','16','-preset','veryfast','-threads','3','-movflags','+faststart',str(tmp)]
            with subprocess.Popen(command,stdin=subprocess.PIPE) as pr:
                for i in range(duration*24):
                    pr.stdin.write(grab(i/24))
                    if i%48==0:print(scene,i,'/',duration*24,round(time.time()-start,1),'sec',flush=True)
                pr.stdin.close()
                if pr.wait()!=0: raise RuntimeError('Encoding failed')
        b.close()
        os.link(tmp,dest)
        print(dest,hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('brief',help='umbra, nightpost, zest, bloom, sunwake or custom JSON path')
    parser.add_argument('-o','--output')
    parser.add_argument('--still',type=float,metavar='SECOND')
    parser.add_argument('--size',type=int,choices=(360,540,720,1080),default=1080,help='Short side in pixels')
    try:render(parser.parse_args())
    except (ValueError,RuntimeError,OSError,ImportError) as e:parser.error(str(e))
