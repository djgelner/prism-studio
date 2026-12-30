"""Create a single-file game with a closed import map. No network or JS build hooks."""
import base64,html,json,sys,re,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def encode(path):return base64.b64encode((root/path).read_bytes()).decode()
def bundle():
 page=(root/'game/index.html').read_text()
 modules={
  'three.core':'node_modules/three/build/three.core.js','three':'node_modules/three/build/three.module.js',
  'base':'src/base.js','data':'src/flight-data.js','world':'src/flight-world.js','sim':'src/flight-sim.js','game':'game/play.js'}
 mapping={};checks=json.loads((root/'review/early/three.json').read_text())['local_files_matching_upstream']
 for key,src in modules.items():
  data=(root/src).read_bytes()
  if key.startswith('three'):
   assert hashlib.sha256(data).hexdigest()==checks['build/'+Path(src).name]['sha256']
  text=data.decode()
  for name,path in modules.items():
   text=re.sub(r"""(from\s+['"])(?:[./\w-]*/)?"""+re.escape(Path(path).name)+r"""(['"])""",r'\g<1>'+name+r'\2',text)
  mapping[key]='data:text/javascript;base64,'+base64.b64encode(text.encode()).decode()
 page=page.replace('@MAP@',json.dumps({'imports':mapping})).replace("blob:; style-src","blob: data:; style-src")
 for key,path in [('ANTON','media/fonts/anton-400.woff2'),('SPACE','media/fonts/space-grotesk-700.woff2'),('AUDIO','game/audio/sunwake.mp3')]:
  page=page.replace('@'+key+'@',encode(path))
 licenses=['LICENSE','node_modules/three/LICENSE','media/fonts/anton-LICENSE.txt','media/fonts/space-grotesk-LICENSE.txt']
 info='Sunwake. Original soundtrack generated with OpenAI Sound.\n\n'+'\n\n'.join((root/p).read_text() for p in licenses)
 return page.replace('</body>','<pre hidden id="credits">'+html.escape(info)+'</pre></body>')
if __name__=='__main__':
 dest=Path(sys.argv[1] if len(sys.argv)>1 else root/'work/Sunwake.html')
 dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open('x',encoding='utf8') as file:file.write(bundle())
 print(dest,dest.stat().st_size)
