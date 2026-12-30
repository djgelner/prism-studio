import ast,json,pathlib,textwrap
P=pathlib.Path
def extract(f,func):
 tree=ast.parse(P('extracts/'+f+'.py').read_text())
 return '\n'.join(ast.unparse(node) for node in tree.body if getattr(node,'name',None)==func)
code="""from __future__ import annotations
import numpy as np
from collections import defaultdict
from types import SimpleNamespace
import json, asyncio, struct, re, base64
"""
for f,name in [('trellis','read_ply'),('trellis','write_ply'),('unirig','Order'),('unity','_normalize_components_to_add'),('godot','csg_create')]:
 code+=extract(f,name)+'\n'
data=json.loads(P('../../../src/flight-data.js').read_text().split('gateData=')[1].split(';')[0])
code+='points='+str(data['positions'])+'\nfaces='+str(data['indices'])+'\n'
code+="""
vertices=np.asarray(points,dtype=np.float32).reshape(-1,3)
tris=np.asarray(faces,dtype=np.int32).reshape(-1,3)
write_ply('/tmp/gate.ply',vertices,tris,np.zeros((0,4)),ascii=False)
header,body=open('/tmp/gate.ply','rb').read().split(b'end_header\\n')
assert len(body)==len(vertices)*12+len(tris)*13
assert np.array_equal(np.frombuffer(body[:12*len(vertices)],'<f4'),vertices.flatten())
for i,row in enumerate(tris):assert struct.unpack_from('<B3i',body,len(vertices)*12+i*13)==(3,*row)
v,t,q=read_ply('/tmp/gate.ply')
assert np.array_equal(v,vertices) and np.array_equal(t,tris) and len(q)==0
print('11',len(vertices),len(tris),len(body))
print('MESH',base64.b64encode(open('/tmp/gate.ply','rb').read()).decode())
cfg=SimpleNamespace(parts={'plane':{'body':['root','engine'],'rotor':['prop']}},parts_order={'plane':['body','rotor']})
order=Order(cfg)
names,parts=order.arrange_names('plane',['prop','root','engine'],[2,None,1])
assert names==['root','engine','prop'] and parts[2]=='rotor'
assert order.make_names('plane',['body','rotor'],4)[-1]=='bone_3'
print('12',names,parts)
out,err=_normalize_components_to_add(['MeshRenderer',{'type_name':'BoxCollider','properties':{'isTrigger':True}}])
assert not err and out[1]['typeName']=='BoxCollider'
assert _normalize_components_to_add([{'typeName':'Transform','properties':4}])[1]
assert _normalize_components_to_add([{}])[1]
print('17',out)
class Stub:
 async def send_command(self,k,p):return k,p
async def require_writable_async(runtime):runtime.checked=True
r=Stub()
command,payload=asyncio.run(csg_create(r,'Track','Bore','cylinder','subtraction'))
assert r.checked and command=='csg_create' and payload['operation']=='subtraction'
print('18',command,payload)
"""
P('slices.txt').write_text(code)
