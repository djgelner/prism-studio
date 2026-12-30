"""Stage specific previously reviewed files from local numbered snapshots. No network, plugins or imports from the snapshots."""
from pathlib import Path
import ast,json,sys,hashlib
HERE=Path(__file__).resolve().parent
def stage(src,dest):
    entries=json.loads((HERE.parent/'sources.json').read_bytes())
    wanted={'asset.sh':(1,'validate-assets.sh'),'profile.py':(10,'validate_render_profile.py'),
        'example.json':(10,'render-profile.v2.example.json'),'trellis.py':(11,'mesh_utils.py'),
        'unirig.py':(12,'order.py'),'addon.py':(16,'addon.py'),'unity.py':(17,'manage_gameobject.py'),
        'godot.py':(18,'handlers/csg.py'),'trace.ts':(19,'ChunkedTraceParser.ts')}
    staged={}
    for target,(num,suffix) in wanted.items():
        entry=entries[num-1]
        item,=[f for f in entry['files'] if f['path'].endswith(suffix)]
        path=src/str(num)
        for part in Path(item['path']).parts:
            if not part or part in ('.','..','/'):raise ValueError('Invalid source path')
            path=path/part
            if path.is_symlink():raise ValueError('Symlink')
        if path.stat().st_size>3000000:raise ValueError('File too large')
        b=path.read_bytes()
        if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=item['sha']:
            raise ValueError('Changed file '+item['path'])
        staged[target]=b
    addon=staged.pop('addon.py').decode()
    bounds,=[n for n in ast.walk(ast.parse(addon)) if isinstance(n,ast.FunctionDef) and n.name=='_world_bounds']
    staged['blender.py']=(ast.get_source_segment(addon,bounds)+'\n').encode()
    dest.mkdir(exist_ok=False)
    for k,b in staged.items():(dest/k).write_bytes(b)
if __name__=='__main__':stage(Path(sys.argv[1]),Path('extracts'))
