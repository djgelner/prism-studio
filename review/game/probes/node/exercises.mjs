import {createElement as h} from 'react';
import {create} from '@react-three/test-renderer';
import {RoundedBox} from '@react-three/drei';
import {Geodetic} from '@takram/three-geospatial';
import {resolveEcctrlAnimationState as state} from 'ecctrl';
import {init,NavMeshQuery} from 'recast-navigation';
import {generateSoloNavMesh} from 'recast-navigation/generators';
import * as T from 'three';
import * as Q from 'three.quarks';
import assert from 'node:assert/strict';
const results={};
async function probe(n,fn){try{results[n]=await fn();console.log(n,results[n])}catch(e){console.error(n,e.message,e.stack.slice(0,290));process.exitCode=1}}
globalThis.IS_REACT_ACT_ENVIRONMENT=true;
await probe(3,async()=>{
 const model=x=>h("mesh",{position:[x,3,2]},h("boxGeometry"),h("meshBasicMaterial"));
 const r=await create(model(0));const mesh=r.scene.children[0].instance;
 await r.update(model(7));assert.equal(mesh.position.x,7);await r.unmount();return {before:0,after:mesh.position.x};
});
await probe(4,async()=>{
 const r=await create(h(RoundedBox,{args:[3,2,1],radius:.12,smoothness:3}));
 const g=r.scene.children[0].instance.geometry;g.computeBoundingBox();
 let size=g.boundingBox.getSize(new T.Vector3()).toArray();assert(g.attributes.position.count>36&&Math.abs(size[0]-3)<1e-4);
 await r.unmount();return {size,vertices:g.attributes.position.count};
});
await probe(5,async()=>{
 const p=new Geodetic(-1.02,.65,120),a=p.toECEF(),b=new Geodetic().setFromECEF(a);
 const error=b.toECEF().distanceTo(a);assert(error<.001);return {ecefDistanceMetres:error,altitude:b.height};
});
await probe(7,async()=>{
 const states=[3,7,15,18,32,1].map(k=>state({isOnGround:!!(k&1),wasOnGround:!!(k&2),isMoving:!!(k&4),runActive:!!(k&8),jumpActive:!!(k&16),isFalling:!!(k&32)}));
 assert.deepEqual(states,['IDLE','WALK','RUN','JUMP_START','JUMP_FALL','JUMP_LAND']);return {states}
});
await probe(8,async()=>{
 await init();
 const verts=[],idx=[];
 for(let x=-9;x<9;x++)for(let z=-9;z<9;z++){
  if(x>=-1&&x<1&&z>=-5&&z<4)continue;
  let i=verts.length/3;verts.push(x,0,z,x,0,z+1,x+1,0,z+1,x+1,0,z);idx.push(i,i+1,i+2,i,i+2,i+3)
 }
 const {success,navMesh}=generateSoloNavMesh(new Float32Array(verts),new Uint32Array(idx),{cs:.2,ch:.2,walkableRadius:2,walkableHeight:5,walkableClimb:2});assert(success);
 const query=new NavMeshQuery(navMesh);
 const r=query.computePath({x:-6,y:.1,z:0},{x:6,y:.1,z:0});
 assert(r.success&&r.path.length>=3&&r.path.some(p=>Math.abs(p.z)>=4));
 const path=r.path.map(p=>[+p.x.toFixed(2),+p.z.toFixed(2)]);
 query.destroy();navMesh.destroy();return {path}
});
await probe(14,async()=>{
 const scene=new T.Scene(),batch=new Q.BatchedRenderer();
 const particles=new Q.ParticleSystem({duration:1,looping:false,startLife:new Q.ConstantValue(.6),startSpeed:new Q.ConstantValue(5),startSize:new Q.ConstantValue(.1),startColor:new Q.ConstantColor(new T.Vector4(1,1,1,1)), emissionOverTime:new Q.ConstantValue(48),shape:new Q.PointEmitter(),material:new T.MeshBasicMaterial({transparent:true}),renderMode:Q.RenderMode.BillBoard});
 scene.add(particles.emitter,batch);batch.addSystem(particles);scene.updateMatrixWorld(true);
 let peak=0;for(let j=0;j<130;j++){batch.update(1/60);peak=Math.max(peak,particles.particleNum)}
 assert(peak>0&&particles.particleNum===0);return {peak,end:particles.particleNum}
});
console.log('RESULT',JSON.stringify(results))
