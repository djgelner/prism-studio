import {begin,track,record,steer,step,over,GOAL,TICKS} from '../src/flight-sim.js'
import {world} from '../src/flight-world.js'
const el=s=>document.getElementById(s),show=(id,yes)=>el(id).hidden=!yes;
const canvas=el('sea'),music=el('music');
const names=['Azure Strait','Coral Run','Razor Sound'];
const base={scene:'sunwake',title:'SUNWAKE',accent:'#ff5021',seed:77};
let stage=1,state,mode='',pointer=null,tape=[],muted=false,context,last=0,time=0,acc=0,held=new Set(),dragId=null,dragStart;
function resize(){
 const k=Math.min(devicePixelRatio,Math.sqrt(1650000/(innerWidth*innerHeight)),1.65);
 canvas.width=Math.round(innerWidth*k);canvas.height=Math.round(innerHeight*k)
}
resize();const ocean=world(canvas,base);
addEventListener('resize',resize);
function best(value=0){
 const key='sunwake.race.v1.'+stage;
 try{let record=Math.max(value,Number(localStorage.getItem(key))||0);if(value)localStorage.setItem(key,String(record));return record}catch{return value}
}
music.volume=.49;
function sound(){
 music.muted=muted;
 if(mode==='fly'&&!muted){
  if(!context&&window.AudioContext)context=new AudioContext();
  if(context?.state==='suspended')context.resume().catch(()=>{});
  music.play().catch(()=>{});
 }else music.pause()
}
function whoosh(hit){
 if(!context||muted)return;
 const length=Math.floor(.33*context.sampleRate),buf=context.createBuffer(1,length,context.sampleRate),data=buf.getChannelData(0);
 let y=0;
 for(let i=0;i<length;i++){
  let p=i/length;
  y+=(Math.random()*2-1-y)*(hit?.19:.037);
  data[i]=y*Math.sin(Math.PI*p)**2*(hit?.51:1.43)
 }
 const node=context.createBufferSource();node.buffer=buf;node.connect(context.destination);node.start()
}
function switchTo(next){
 mode=next;document.body.dataset.screen=mode;
 held.clear();pointer=dragId=null;acc=0;last=0;
 const menu=mode==='title',play=mode==='fly';
 for(const id of ['home','brand','keys','record'])show(id,menu)
 show('flight',play);show('pause',play);show('panel',!menu&&!play);show('cover',!play);
 show('save',mode==='end');sound();
}
function menu(n=stage){
 stage=(n+2)%3+1;state=begin(track(stage));
 el('place').textContent=names[stage-1];
 el('course').textContent='0'+stage+'   /   '+['Cruise','Sport','Expert'][stage-1];
 el('best').textContent=best()+' PTS';switchTo('title');
}
function launch(){state=begin(track(stage));tape=[];music.currentTime=0;switchTo('fly')}
function panel(pause=false){
 const ok=state.hits>=GOAL;
 switchTo(pause?'pause':'end');
 el('eyebrow').textContent=names[stage-1];
 el('result').textContent=pause?'PAUSED':ok?'QUALIFIED':'TRY AGAIN';
 el('details').textContent=pause?'Steer with A/D, the arrow keys or drag. Keep the yellow line inside the green target.':state.hits+' / 10 gates · '+state.score+' pts · '+state.best+' in a row';
 el('again').textContent=pause?'Resume':ok?'Next course':'Retry';
 if(!pause)best(state.score)
}
function toggle(){if(mode==='fly')panel(true);else if(mode==='pause')switchTo('fly')}
function proceed(){
 if(mode==='pause')toggle();
 else if(mode==='end'&&state.hits>=GOAL)menu(stage+1);
 else launch();
}
el('save').onclick=()=>{
 let commands=tape.map(v=>v.slice());
 if(state.tick<TICKS)commands.push([TICKS-state.tick,0]);
 const payload={...base,lines:[names[stage-1].toUpperCase()],stage,tape:commands};
 const url=URL.createObjectURL(new Blob([JSON.stringify(payload)],{type:'application/json'})),link=document.createElement('a');
 link.download='sunwake-'+stage+'-'+state.score+'.json';link.href=url;link.click();setTimeout(()=>URL.revokeObjectURL(url),1800);
}
el('start').onclick=launch;el('again').onclick=proceed;el('pause').onclick=toggle;el('back').onclick=()=>menu();
el('prev').onclick=()=>menu(stage-1);el('next').onclick=()=>menu(stage+1);
el('fs').onclick=()=>{const promise=document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();promise.catch(()=>{})};
show('fs',document.fullscreenEnabled);
el('audio').onclick=()=>{
 muted=!muted;el('audio').setAttribute('aria-pressed',String(!muted));el('audio').setAttribute('aria-label',muted?'Enable sound':'Mute sound');
 el('wave').setAttribute('d',muted?'m16 9 6 6m0-6-6 6':'M16 8q4 4 0 8m3-11q7 7 0 14');sound()
};
addEventListener('keydown',e=>{
 if(e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.code==='Tab')return;
 if(e.code==='Space'||e.code==='Enter'){
  if(document.activeElement?.matches('button:focus-visible')&&!document.activeElement.hidden&&document.activeElement.offsetWidth)return;
  e.preventDefault();if(!e.repeat&&mode!=='fly')proceed();return;
 }
 if(['KeyP','Escape'].includes(e.code)&&!e.repeat)toggle();
 if(e.code==='KeyR'&&!e.repeat&&mode!=='title')launch();
 if(['ArrowLeft','ArrowRight','KeyA','KeyD'].includes(e.code)){
  e.preventDefault();if(mode==='title'&&!e.repeat)menu(stage+(['KeyA','ArrowLeft'].includes(e.code)?-1:1));
  else if(mode==='fly'){held.add(e.code);pointer=null}
 }
});
addEventListener('keyup',e=>held.delete(e.code));
canvas.onpointerdown=e=>{
 if(mode!=='fly')return;
 dragId=e.pointerId;canvas.setPointerCapture(dragId);dragStart={x:e.clientX,air:state.x};
 pointer=state.x;
};
canvas.onpointermove=e=>{
 if(e.pointerId===dragId)pointer=Math.max(-8.25,Math.min(8.25,dragStart.air+(e.clientX-dragStart.x)*21.5/innerWidth));
};
canvas.onlostpointercapture=()=>{pointer=dragId=null};
document.addEventListener('visibilitychange',()=>{if(document.hidden&&mode==='fly')panel(true)});
addEventListener('blur',()=>{if(mode==='fly')panel(true)});
function paint(dt){
 if(mode==='fly'){
  acc+=Math.min(dt,.19);
  while(acc>=1/60){
   acc-=1/60;
   let keys=+(held.has('ArrowRight')||held.has('KeyD'))-(held.has('ArrowLeft')||held.has('KeyA'));
   const input=pointer===null?keys:steer(state,pointer);
   record(tape,input);const event=step(state,input);
   if(event)whoosh(event.hit);
   if(over(state)){panel();break}
  }
  const e=state.events.at(-1),g=state.course.gates[state.next];
  el('hits').textContent=state.hits+' / 10';el('points').textContent=state.score;el('combo').textContent='×'+state.streak;
  el('feedback').textContent=e&&state.tick-e.tick<48?(e.hit?(e.perfect?'BULLSEYE':'GATE')+'  +'+e.points:'MISSED'):'';
  el('mark').style.left=50+(g?.x||0)*100/16.5+'%';el('pilot').style.left=50+state.x*100/16.5+'%';
  el('tip').textContent=state.tick<135?'Steer the yellow bar into the green':g?'GATE '+(state.next+1)+'  /  '+Math.ceil((g.tick-state.tick)/60*state.course.speed)+' M':'FINISH';
  if(!muted&&music.readyState>=2&&Math.abs(music.currentTime-state.tick/60)>.65)music.currentTime=state.tick/60;
 }
 if(mode==='title')time+=Math.min(.08,dt);
 const metrics=ocean.draw(state,mode,mode==='title'?time:state.tick/60);
 return {mode,tick:state.tick,x:state.x,score:state.score,hits:state.hits,stage,...metrics}
}
function frame(now){if(mode==='title'||mode==='fly'||!last)paint(last?(now-last)/1000:0);last=now;requestAnimationFrame(frame)}
menu();
show('fault',false);
requestAnimationFrame(frame)
