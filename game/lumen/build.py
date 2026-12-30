"""Assemble the route puzzle from reviewed local components and baked data."""
import sys,json
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from build import encode,root,bundle
import re,html
def pack():
    common=bundle()
    mods=json.loads(re.search('<script type="importmap">(.*?)</script>',common)[1])['imports']
    imports={k:mods[k] for k in ('three','three.core')}
    doc=(base/'index.html').read_text()
    for name,path in [('FONT','media/fonts/space-grotesk-700.woff2'),('TITLE','media/fonts/anton-400.woff2'),('FX','game/lumen/switch.wav')]:
        doc=doc.replace('@'+name+'@',encode(path))
    data=json.loads((base/'map.json').read_text())
    credits='\n'.join((root/n).read_text() for n in ['LICENSE','node_modules/three/LICENSE','media/fonts/anton-LICENSE.txt','media/fonts/space-grotesk-LICENSE.txt'])
    return doc.replace('@IMPORT@',json.dumps(dict(imports=imports))).replace('@MAP@',json.dumps(data,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')).replace('@PLAY@',(base/'play.js').read_text()).replace('@CREDITS@',html.escape(credits))
if __name__=='__main__':
    with open(sys.argv[1],'x',encoding='utf8') as out:out.write(pack())
