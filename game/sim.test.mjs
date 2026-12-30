import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {track,begin,step,auto,replay,record,TICKS} from '../src/flight-sim.js';
for(const stage of [1,2,3]){
 test('Course '+stage+' reproduces every steering tick and separates a pass from a loss',()=>{
  const course=track(stage),s=begin(course),runs=[],xs=[s.x];
  for(let i=0;i<TICKS;i++){
   const u=auto(s);record(runs,u);step(s,u);xs.push(s.x);
  }
  const frames=replay(course,runs);
  assert.deepEqual(frames.map(f=>f.x),xs);assert.deepEqual(frames.at(-1),s);
  assert.equal(s.hits,10);assert.ok(replay(course,[[1440,0]]).at(-1).hits<7);
 })
}
test('Browser recording survives replay',()=>{
 const b=JSON.parse(read(new URL('proof/run.json',import.meta.url)));
 const s=replay(track(b.stage,b.seed),b.tape).at(-1);
 assert.deepEqual([s.score,s.hits,s.best],[2625,10,10])
});
test('All route pairs are walkable and the puzzle has a solution',()=>{
 const {walls,routes,sites,burst}=JSON.parse(read(new URL('lumen/map.json',import.meta.url)));
 let n=0;
 const cost=routes.map((row,i)=>row.map((p,j)=>{
  if(i===j)return 0;
  n++;assert.deepEqual(p[0],sites[i]);assert.deepEqual(p.at(-1),sites[j]);
  let d=0;
  for(let k=1;k<p.length;k++){
   let [x,z]=p[k-1],[x2,z2]=p[k];
   d+=Math.hypot(x-x2,z-z2);
   for(let l=0;l<=150;l++){
    const u=x+(x2-x)*l/150,v=z+(z2-z)*l/150;
    assert(!walls.some(([a,b,c,f])=>u>=a&&u<c&&v>=b&&v<f))
   }
  }return Math.round(d)
 }));
 assert.equal(n,42);assert.equal(burst[2].length,26);assert.equal(burst.at(-1).length,0);
 const totals=[];
 function enumerate(at,left,sum){
  if(!left.length)totals.push(sum)
  for(const next of left)enumerate(next,left.filter(k=>k!==next),sum+cost[at][next]);
 }
 enumerate(0,[1,2,3,4,5,6],0);assert.equal(totals.length,720);
 assert.equal(Math.min(...totals),44);
 console.log(totals.filter(v=>v<=48).length+' winning routes of '+totals.length)
});
