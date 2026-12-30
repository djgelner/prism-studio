"""Run only after reviewing and staging the single bounds helper."""
import bpy,mathutils,json
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path('../../../game/Gate.glb').resolve()))
exec(Path('extracts/blender.py').read_text(),globals())
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert len(meshes)==1
bounds=_world_bounds(meshes)
extent=[round(b-a,4) for a,b in zip(*bounds)]
assert sorted(extent)==[.46,7.12,7.12]
assert len(meshes[0].data.polygons)==540
print('RESULT',json.dumps(dict(extent=extent,faces=len(meshes[0].data.polygons))))
