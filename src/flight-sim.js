// 60 Hz. A tape stores the pilot's signed steering commands, never executable code.
export const HZ=60, TICKS=1440, GOAL=7, LIMIT=1.34;
export const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
export function track(stage=1,seed=77){
 const speed=[20,23,26][stage-1],xs=[[0,-3.5,2.7,5.6,-.9,-5,1.3,5,-2.8,.6],[0,4.4,-3.6,3.7,-5.1,1,5.2,-2.7,-5,3.4],[1,-5.3,2,5.9,-3.2,4.6,-4.8,4.8,-4.8,0]][stage-1];
 return {speed,stage,gates:xs.map((x,i)=>({tick:150+i*[120,103,91][stage-1],x:x*(seed%2?1:-1)}))};
}
export function begin(c){return {course:c,tick:0,x:0,v:0,bank:0,hits:0,streak:0,best:0,score:0,next:0,events:[]}}
export const over=s=>s.tick>=s.course.gates.at(-1).tick+78;
export function steer(s,x){
 const dx=x-s.x;
 return clamp(dx*.95-s.v*.085,-1,1)
}
export function auto(s){
 const g=s.course.gates[s.next];
 return g?steer(s,g.x):0;
}
export function step(s,input){
 const v=clamp(Math.round(input*100),-100,100)/100;
 s.tick++;
 s.v+=(v*9.8-s.v)*.135;
 s.bank+=(s.v/9.8-s.bank)*.109;
 s.x=clamp(s.x+s.v/HZ,-8.25,8.25);
 if(Math.abs(s.x)===8.25)s.v=0;
 const g=s.course.gates[s.next];if(!g||s.tick!==g.tick)return;
 const error=Math.abs(s.x-g.x),hit=error<=LIMIT,perfect=error<=.55;
 s.streak=hit?s.streak+1:0;s.hits+=+hit;
 s.best=Math.max(s.best,s.streak);
 const points=hit?(perfect?150:100)+25*(s.streak-1):0;
 s.score+=points;
 const e={tick:s.tick,id:s.next++,hit,perfect,points,error,x:g.x};s.events.push(e);return e;
}
export function record(arr,value){
 let n=Math.round(clamp(value,-1,1)*100);
 if(arr.length&&arr.at(-1)[1]===n)arr.at(-1)[0]++;else arr.push([1,n]);
}
export function replay(course,runs){
 const s=begin(course),frames=[],commands=[];
 if(runs)for(const [n,v] of runs)for(let i=0;i<n;i++)commands.push(v/100);
 for(let i=0;i<=TICKS;i++){
  frames.push({...s,events:s.events.slice()});
  if(i<TICKS)step(s,runs?commands[i]??0:auto(s));
 }
 return frames;
}
