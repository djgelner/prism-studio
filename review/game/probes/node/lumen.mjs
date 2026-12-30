// Convert a small WGS84 survey into a playable map and a complete routing table.
import {Geodetic,Ellipsoid} from '@takram/three-geospatial';
import {init,NavMeshQuery} from 'recast-navigation';
import {generateSoloNavMesh} from 'recast-navigation/generators';
import {createElement as h} from 'react';
import {create} from '@react-three/test-renderer';
import {RoundedBox} from '@react-three/drei';
import {resolveEcctrlAnimationState as state} from 'ecctrl';
import * as T from 'three';
import * as Q from 'three.quarks';
import assert from 'node:assert/strict';
globalThis.IS_REACT_ACT_ENVIRONMENT=true;
let seed=170;
Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const round=(x)=>+x.toFixed(4);
const survey=[[-80,0],[-80,54],[0,62],[80,54],[80,0],[80,-54],[-80,-54]];
const origin=new Geodetic(-1.02,.65,120).toECEF();
const local=Ellipsoid.WGS84.getEastNorthUpFrame(origin).invert();
const sites=survey.map(([dl,dp])=>{
 const p=new Geodetic(-1.02+dl*Math.PI/180e6,.65+dp*Math.PI/180e6,120).toECEF().applyMatrix4(local);
 return [round(p.x),round(-p.y)]
});
const walls=[[-1,-4,1,4],[-6,-3,-4,1],[4,-1,6,3]];
const blocked=(x,z)=>walls.some(([a,b,c,d])=>x>=a&&x<c&&z>=b&&z<d);
await init();
const verts=[],idx=[];
for(let x=-9;x<9;x++)for(let z=-9;z<9;z++){
 if(blocked(x,z))continue;
 let i=verts.length/3;verts.push(x,0,z,x,0,z+1,x+1,0,z+1,x+1,0,z);idx.push(i,i+1,i+2,i,i+2,i+3)
}
const {success,navMesh}=generateSoloNavMesh(new Float32Array(verts),new Uint32Array(idx),{cs:.15,ch:.2,walkableRadius:3,walkableHeight:5,walkableClimb:2});
assert(success);
const query=new NavMeshQuery(navMesh);
const routes=sites.map(([x,z],i)=>sites.map(([a,b],j)=>{
 if(i===j)return [];
 const r=query.computePath({x,y:.1,z},{x:a,y:.1,z:b});
 assert(r.success&&r.path.length>=2);
 const path=r.path.map(p=>[round(p.x),round(p.z)]);
 assert(Math.hypot(path.at(-1)[0]-a,path.at(-1)[1]-b)<.04);
 for(let k=1;k<path.length;k++){
  const [u,v]=path[k-1],[w,y]=path[k];
  for(let n=0;n<=120;n++)assert(!blocked(u+(w-u)*n/120,v+(y-v)*n/120))
 }
 return path;
}));
query.destroy();navMesh.destroy();
const r=await create(h(RoundedBox,{args:[1,.84,.8],radius:.2,smoothness:2}));
const g=r.scene.children[0].instance.geometry;
const hull={points:[...g.attributes.position.array].map(round),normals:[...g.attributes.normal.array].map(round)};
assert(!g.index&&hull.points.length>80);await r.unmount();
const states=Array.from({length:64},(_,k)=>state({isOnGround:!!(k&1),wasOnGround:!!(k&2),isMoving:!!(k&4),runActive:!!(k&8),jumpActive:!!(k&16),isFalling:!!(k&32)}));
const scene=new T.Scene(),batch=new Q.BatchedRenderer();
const particles=new Q.ParticleSystem({duration:1,looping:false,startLife:new Q.ConstantValue(.56),startSpeed:new Q.ConstantValue(5),startSize:new Q.ConstantValue(.1),startColor:new Q.ConstantColor(new T.Vector4(1,1,1,1)),emissionOverTime:new Q.ConstantValue(0),emissionBursts:[{time:0,cycle:1,interval:0,probability:1,count:new Q.ConstantValue(26)}],shape:new Q.PointEmitter(),material:new T.MeshBasicMaterial({transparent:true}),renderMode:Q.RenderMode.BillBoard});
scene.add(particles.emitter,batch);batch.addSystem(particles);scene.updateMatrixWorld(true);
const burst=Array.from({length:20},()=>{
 batch.update(1/30);
 return particles.particles.slice(0,particles.particleNum).map(p=>p.position.toArray().map(round))
});
assert(burst[2].length===26&&burst.at(-1).length===0);
console.log('DATA '+JSON.stringify({sites,walls,routes,hull,states,burst}));
