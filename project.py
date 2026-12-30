"""Prepare a fresh production folder or verify a trusted local export."""
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
from toolchain import command as media_command
from studio import ROOT,SCENES,read_recipe,default_audio

STAGES=[('Research and script',1,3),('Picture',4,13),('Audio',14,15),('Edit and deliver',16,20)]
START={
 'umbra':['0–4 · size comparison','4–9 · align the disks','9–16 · corona and explanation'],
 'nightpost':['0–4 · open the set','4–9 · train crosses the bridge','9–13 · letter flies','13–16 · windows light'],
 'zest':['0–2 · can opens','2–4 · label detail','4–6 · spin','6–8 · low angle','8–12 · pack shot'],
 'bloom':['0–4 · trace one rose','4–8 · turn the curve','8–12 · unfold','12–16 · closing title'],
 'sunwake':['0–2 · open on the seaplane','2–21 · run the course','21–24 · land the score'],
 'original':['Opening image','Turn','Payoff']}
def new(slug,scene):
 if not re.fullmatch('[a-z][a-z0-9-]{0,47}',slug):raise ValueError('Use a lowercase job name starting with a letter, up to 48 characters. Hyphens and digits are allowed.')
 jobs=ROOT/'work'
 if jobs.is_symlink(): raise ValueError('Use a local work folder')
 dest=jobs/slug
 registry=json.loads((ROOT/'review/registry.json').read_text())
 assert [r['id'] for r in registry]==list(range(1,21))
 if dest.exists():raise ValueError('That job already exists. Choose a fresh name.')
 recipe=read_recipe(scene) if scene!='original' else None
 dest.mkdir(parents=True,exist_ok=False)
 for d in ['assets','exports','proof']:(dest/d).mkdir()
 if recipe:(dest/'brief.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2)+'\n')
 with (dest/'assets.csv').open('x',newline='') as f:
  w=csv.writer(f);w.writerow(['file','creator or source','license or consent','permitted use','status'])
  if recipe:w.writerow([str(default_audio(recipe).relative_to(ROOT)),'OpenAI Sound','Generated for this cut','Score','In template'])
 whole=[f'# {slug}','',f'Starting point — {scene}','', '## Creative brief','- Audience','- One takeaway','- Frame and running time','- Source checks','- Music or voice','- Delivery','', '## Shot list','| Time and beat | Picture | Words | Sound |','|---|---|---|---|']
 whole.extend(f'| {beat} | | | |' for beat in START[scene])
 whole.extend(['','## Tools by stage','Read [the evidence](../../REVIEW.md) before expanding the workflow. Entries here are a production checklist. No plugins are loaded.'])
 for heading,lo,hi in STAGES:
  whole.extend(['','### '+heading])
  for e in registry[lo-1:hi]:
   state={'candidate':'in use','reference':'guide only','worker':'isolated component','hold':'disabled · hold'}[e['decision']]
   whole.append(f"- {e['id']:02} {e['name']} · {state}")
 whole+=['','## Delivery','- [ ] Verify rights and claims','- [ ] Review stills, motion and sound','- [ ] Decode and inspect the export','- [ ] Record master hash and any limitations','']
 (dest/'plan.md').write_text('\n'.join(whole))
 print(dest/'plan.md')
def check(path):
 p=path.resolve(strict=True)
 if p.suffix.lower()!='.mp4' or not p.is_file():raise ValueError('Expected a trusted local MP4')
 opts=['-v','error','-protocol_whitelist','file','-f','mov']
 j=json.loads(subprocess.check_output([*media_command('ffprobe'),*opts,'-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration,channels,sample_rate','-of','json',str(p)]))
 v,a=([s for s in j['streams'] if s['codec_type']==k] for k in ['video','audio'])
 if len(v)!=1 or len(a)!=1 or v[0]['codec_name']!='h264' or a[0]['codec_name']!='aac':raise ValueError('Expected one H.264 picture and one AAC track')
 if abs(float(v[0]['duration'])-float(a[0]['duration']))>.05:raise ValueError('Track durations differ by more than 50 ms')
 subprocess.run([*media_command('ffmpeg'),'-nostdin','-xerror',*opts,'-i',str(p),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
 with p.open('rb') as f:j.update(file=p.name,sha256=hashlib.file_digest(f,'sha256').hexdigest(),decode='PASS')
 return j
def finish(args):
 """Create all delivery files in a new directory, with no mutation of previous work."""
 import tempfile
 import bench,studio
 spec=read_recipe(args.brief)
 scene=spec['scene']
 duration=SCENES[scene][0]
 when=args.poster if args.poster is not None else dict(umbra=8.65,nightpost=10.5,zest=9.5,bloom=10.6,sunwake=5.9)[scene]
 if not 0<=when<duration:raise ValueError('Poster time must fall within the scene')
 dest=args.folder.absolute()
 if dest.exists() or dest.is_symlink():raise ValueError('Choose a new delivery folder.')
 dest.parent.mkdir(exist_ok=True,parents=True)
 def save(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
 with tempfile.TemporaryDirectory(dir=dest.parent) as td:
  out=Path(td)/'release'
  out.mkdir()
  brief=out/'brief.json'
  save(brief,spec)
  if scene=='bloom':
   print('Checking the four curves and title timing against the renderer',flush=True)
   if bench.geometry()!=(ROOT/'src/bloom-data.js').read_bytes():
    raise ValueError('Computed geometry differs from the reviewed scene data. Check source changes before rendering.')
  audio=args.wav if args.wav else default_audio(spec)
  if not audio.is_file() or audio.stat().st_size>32*1024**2:raise ValueError('Use one local PCM16 WAV up to 32 MiB')
  data=audio.read_bytes()
  inspect=json.loads(bench.run('voicebox',data,params=['inspect']))
  if abs(inspect['seconds']-duration)>.001:raise ValueError(f'This scene needs a {duration}-second score')
  track=None
  if args.wav:
   track=out/'leveled.wav'
   track.write_bytes(bench.run('voicebox',data))
   inspect['leveled_sha256']=bench.sha(track.read_bytes())
  inspect['source_sha256']=bench.sha(data)
  save(out/'audio.json',inspect)
  main=out/'master.mp4'
  studio.render(argparse.Namespace(brief=str(brief),still=None,output=str(main),size=args.size),soundtrack=track)
  save(out/'master.json',check(main))
  preview=out/'screening.mp4'
  side=min(720,args.size)
  scale=f'{side}:-2' if scene=='zest' else f'-2:{side}'
  subprocess.run([*media_command('ffmpeg'),'-nostdin','-v','error','-n','-protocol_whitelist','file','-f','mov','-i',str(main),'-vf','scale='+scale,'-c:v','libx264','-preset','fast','-threads','3','-crf','22','-maxrate','2400k','-bufsize','4M','-c:a','copy','-movflags','+faststart',str(preview)],check=True)
  save(out/'screening.json',check(preview))
  bench.extras(preview,when,out/'art')
  (out/'checksums.sha256').write_text(''.join(bench.sha(f.read_bytes())+'  '+f.relative_to(out).as_posix()+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
  if dest.exists() or dest.is_symlink():raise ValueError('Destination created while rendering. Please pick a fresh name.')
  out.rename(dest)
 print(dest/'master.mp4')
if __name__=='__main__':
 parser=argparse.ArgumentParser();actions=parser.add_subparsers(dest='action',required=True)
 init=actions.add_parser('new');init.add_argument('slug');init.add_argument('--scene',choices=START,default='original')
 inspect=actions.add_parser('check');inspect.add_argument('path',type=Path)
 deliver=actions.add_parser('finish',help='Render and validate a master, playback copy, suggested cuts and 24-color poster')
 deliver.add_argument('brief',help='Starter scene name or JSON path')
 deliver.add_argument('folder',type=Path,help='New output folder')
 deliver.add_argument('--wav',type=Path,help='Optional authorized PCM16 score matching scene duration, leveled by Voicebox')
 deliver.add_argument('--size',type=int,default=1080,choices=[360,540,720,1080])
 deliver.add_argument('--poster',type=float,help='Poster time in seconds')
 try:
  args=parser.parse_args()
  if args.action=='new':new(args.slug,args.scene)
  elif args.action=='finish':finish(args)
  else:print(json.dumps(check(args.path),indent=2))
 except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as e:parser.error(str(e))
