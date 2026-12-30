"""Build the offline desk and human-readable review from the checked assets."""
from pathlib import Path
from base64 import b64encode
from studio import ROOT, SCENES, read_recipe
import hashlib,json,os
os.chdir(ROOT)
read=lambda p:Path(p).read_text()
encode=lambda p:b64encode(Path(p).read_bytes()).decode()
js=lambda o:json.dumps(o,separators=(',',':')).replace('<',r'\u003c')
data=dict(fonts={},sources={},films={})
for face,name in [('Space','space-grotesk'),('DM','dm-sans'),('Anton','anton'),('Fraunces','fraunces')]:
 for weight in [400,700] if face!='Anton' else [400]:
  data['fonts'][face+'.'+str(weight)]='data:font/woff2;base64,'+encode(f'media/fonts/{name}-{weight}.woff2')
for s in ['umbra','nightpost','zest','bloom','base','bloom-data']:
 data['sources'][s]=read(f'src/{s}.js')
checks=json.loads(read('review/early/three.json'))['local_files_matching_upstream']
for m in ['three.core','three.module']:
 p='build/'+m+'.js'
 assert hashlib.sha256(Path('node_modules/three/'+p).read_bytes()).hexdigest()==checks[p]['sha256']
 data['sources'][m]=read('node_modules/three/'+p)
for id in ['bloom','umbra','nightpost','zest']:
 sec=SCENES[id][0]
 prefix='console/'+id
 card='console/cards/'+id+'/'
 meta=json.loads(read(card+'media.json'))
 assert meta['input']==hashlib.sha256(Path(prefix+'.mp4').read_bytes()).hexdigest()
 assert meta['print']==hashlib.sha256(Path(card+'print.png').read_bytes()).hexdigest()
 cuts=[r['start'] for r in json.loads(read(card+'cuts.json'))['shots']]
 assert cuts and cuts[0]==0 and all(0<=v<sec for v in cuts)
 data['films'][id]=dict(cuts=cuts,card='data:image/png;base64,'+encode(card+'print.png'),brief=read_recipe(id),sec=sec,poster='data:image/jpeg;base64,'+encode(prefix+'.jpg'),video=encode(prefix+'.mp4'),aac=encode(prefix+'.aac'))
data['licenses']='Prism • Four original scores and scenes. In Bloom uses an evaluated Remotion 4.0.552 title track and ManimGL geometry. Confirm Remotion license eligibility for commercial use. Rea Video supplied transition estimates. The prints use ComfyUI palette reduction. Voicebox leveled In Bloom. Music generated for these films with OpenAI Sound. Zest is a fictional design study. The eclipse is a time-compressed illustration. Do not use it to guide solar observation. Videos encoded with FFmpeg. Three.js r188 and Latin font subsets from Fontsource are embedded. The review links to upstream work. No third-party templates or sample videos were embedded.\n\n'+read('node_modules/three/LICENSE')+'\n\n'+'\n\n'.join(read(p) for p in sorted(Path('media/fonts').glob('*LICENSE.txt')))
entries=sum((json.loads(read('review/'+stage+'.json')) for stage in ['early','late']),[])
assert [e['id'] for e in entries]==list(range(1,21))
workers={
 1:('vision/rea',7,'Prism runs local shot and transition analysis on trusted constant-rate MP4 files. Remote analysis, OCR and model loaders are off.', 'The detector found both edits in the test fixture. Click a suggested cut in the player to inspect it. Camera moves can create false positives.'),
 9:('vision/manim',7,'Use ManimGL curve evaluation and easing through the isolated rose generator. No scene imports, TeX or arbitrary code.', 'The worker returned 3,073 samples for In Bloom. The full curve matched its analytic reference within 0.000001.'),
 13:('models/comfy',6,'Prism runs the CPU ImageQuantize node on trusted PNG stills. The server, model loader and custom nodes stay off.', 'Each film has a 24-color print. The installed Pillow release has an ImageMath advisory. This path does not invoke ImageMath. Recheck GHSA-rr9w-vmjp-9cg9 on refresh.'),
 14:('models/voicebox',6,'Inspect, level or trim approved WAV files. There is no microphone access, speech generation or voice cloning.', 'The worker leveled the 16-second Sound score for In Bloom. Its RMS target is distinct from perceived loudness.'),
 15:('models/ace',3,'Validate duration and sampler settings only. Music synthesis, downloads, sharing and the server stay off.', 'Configuration checks included a 16-second preset and rejected out-of-range settings. This gives no evidence about audio quality.'),
 18:(None,7,'Remotion 4.0.552 calculates frame timing for evaluation. Confirm license eligibility before commercial work. The renderer, browser download and arbitrary compositions are excluded.', 'The core spring and interpolation functions produced a 96-frame title track used in In Bloom. Repeated runs returned identical timing.')}
for e in entries:
 if e['id'] in workers:
  sub,certainty,use,evidence=workers[e['id']]
  e.update(decision='worker',certainty=certainty,use=use,evidence=evidence)
  if sub:
   rec=json.loads(read('workers/'+sub+'/sources.json'))
   for row in (rec if isinstance(rec,list) else rec['files']):
    if row['url'] not in e['sources']: e['sources'].append(row['url'])
 if e['id']==7:
  e.update(certainty=8,evidence='The paper scene uses perspective projection and the beverage spot uses WebGL. Both completed full HD exports. Test frame time and graphics support on each new device.')
 if e['id']==4:
  e.update(certainty=6,evidence='The README links to 133 distinct style guides. The eclipse film tests the timing and layout guidance at phone size. Audience comprehension is unmeasured.')
 if e['id']==8:
  e.update(certainty=6,evidence='The Night Post uses hinged cutouts, perspective, layer shadows and printed edge highlights. Audience preference and the full upstream runtime remain untested.')
 if e['id']==20:
  e.update(revision='7:7.1.6-0+deb13u1',why='Prism uses its own Debian security build of FFmpeg, ffprobe and eight matching libraries. The original system installation is unchanged.',use='Use the project commands on trusted generated frames, scores and exports. Keep security updates current. Separate untrusted media ingestion requires its own isolation.',evidence='The update verified the signed Debian security index, package hashes, extracted files and library paths. All four screening copies passed full decode. See proof/upgrade/ffmpeg.json.')
  e['sources'].append('https://deb.debian.org/debian-security/dists/trixie-security/InRelease')
 for u in e['sources']: assert u.startswith(('https://github.com/','https://deb.debian.org/'))
data['review']=entries
Path('review/registry.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
out=read('console/template.html')
for tag,font in [('SPACE','Space.700'),('DM','DM.400'),('BOLD','DM.700')]:
 out=out.replace('@'+tag+'@',data['fonts'][font])
out=out.replace('@@EXPORT@@',read('console/export.js')).replace('@@APP@@',read('console/app.js')).replace('@@DATA@@',js(data))
Path('Prism.html').write_text(out)
labels={'candidate':'In use','reference':'Guide only','hold':'Hold','worker':'Isolated'}
score=lambda e:e['impact']*e['certainty']
out=['''# Can these 20 projects run in Codex?

**Prism uses two tools directly and selected features from six isolated workers.** The post combines agent instructions, frameworks, model applications, editors and a system encoder. Ordinary code can run in a compatible environment. Claude hooks, home-directory installers, provider accounts and model permissions need separate decisions. Several guides explicitly discuss Codex, including Explainer Video, Papercraft and HyperFrames.

The [source post](https://x.com/Jackmudr/status/2137199305437880557) supplied 17 visible GitHub paths. For Cinecode, Scarlet and NeonClipping, the candidate sources below do not confirm the original author's intended repository. Short links and embedded directives were not followed as installation instructions.

## Decisions

- **In use** covers two specific tools and only the paths used here. Three.js 0.188.0 is installed inside the project with lifecycle scripts disabled. The lock matches the npm package. The [upstream file comparison](review/early/three.json) includes the two browser modules. The [npm audit](proof/npm-audit.json) reported zero known issues in that one-package tree.
- **FFmpeg 7.1.6** is installed inside this project on the production host. [Signed update record](proof/upgrade/ffmpeg.json). Keep third-party inputs separate. OpenCV in the Rea worker has its own decoder.
- **Isolated** covers six narrow operations, including one settings validator. [Worker guide](WORKERS.md) · [Live isolation checks](proof/upgrade/isolation.json). The full applications and model loaders remain off. Remotion use here is for evaluation. Confirm license eligibility before commercial work.
- **Guide only** covers seven references. Prism applies selected techniques independently.
- **Hold** covers five proposals with unresolved identity, permissions or control issues.

The review combines static inspection with tests of these specific operations. It does not cover every dependency, binary, future update, model or remote service. Project support software, including the existing Chromium and Playwright, is outside the 20. The CLI uses Playwright's default Chromium configuration with the browser sandbox off and enables software WebGL. It intercepts page requests and supplies only local resources. Treat all render code as trusted and keep secrets out of the rendering environment. The standalone HTML uses your normal browser and has no automatic network requests.

## Expected value for these films

Impact estimates creative or production benefit. Certainty rates evidence for that benefit. Each runs from 1 to 10. Their product determines review priority, independently of the safety decision. Ties have similar priority. Successful outputs raised Three.js from 6 to 8 certainty and the tested explainer and paper techniques from 5 to 6. Unmeasured viewer outcomes keep those scores lower. Isolated scores reflect the narrower tested operations. ACE-Step remains low because its check produces no audio. Initial opinions and digests remain in [early](review/early.json) and [late](review/late.json) records.

| # | Project | Decision | Impact | Certainty | Priority |
|---|---|---|---:|---:|---:|''']
for e in sorted(entries,key=lambda x:-score(x)):
 out.append(f"| {e['id']:02} | {e['name']} | {labels[e['decision']]} | {e['impact']} | {e['certainty']} | {score(e)} |")
out.append('\n## Findings in post order')
for e in entries:
 out.extend([f"\n### {e['id']:02} · {e['name']}\n",f"**{labels[e['decision']]}** · {e['kind']} · {e['license'].rstrip('.')}.\n",e['why']+'\n',e['use']+'\n',e['evidence']+'\n',' · '.join(f"[{i+1} {u.split('/')[-1].split('#')[0]}]({u})" for i,u in enumerate(e['sources']))+'\n'])
out.extend(['## Evidence index\n','[Early file digests](review/early/sources.json) · [Late file digests](review/late/sources.json) · [Post claim checks](review/early/checks.md) · [All decisions as JSON](review/registry.json) · [Encoding fixtures](review/late/roundtrip.json)'])
Path('REVIEW.md').write_text('\n'.join(out)+'\n')
