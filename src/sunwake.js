import {world} from './flight-world.js'
import {track,replay} from './flight-sim.js'
import {ease} from './base.js'
export async function create(proj,scale){
 const view=document.createElement('canvas');
 view.width=Math.round(1920*scale);view.height=Math.round(1080*scale);
 const scene=world(view,proj),tape=replay(track(proj.stage,proj.seed),proj.tape);
 return (ctx,t)=>{
  const s=tape[Math.round(t*60)];
  scene.draw(s,'film',t);ctx.drawImage(view,0,0,1920,1080);
  ctx.save();
  const shade=ctx.createLinearGradient(0,640,0,1080);shade.addColorStop(0,'rgba(8,25,49,0)');shade.addColorStop(1,'rgba(8,25,49,.58)');
  ctx.fillStyle=shade;ctx.fillRect(0,640,1920,440);
  const label=(text,x,y,size,face='Space',color='#fff6d5',max=1530)=>{
   ctx.fillStyle=color;ctx.font='700 '+size+'px '+face;ctx.fillText(text,x,y,max);
  };
  ctx.shadowColor='rgba(1,19,34,.62)';ctx.shadowBlur=11;ctx.shadowOffsetY=4;
  if(t<2||t>=21.47){
   const open=t<2;
   ctx.globalAlpha=open?1-ease(1.64,2,t):ease(21.47,21.9,t);
   ctx.save();ctx.translate(86,934);ctx.transform(1,0,-.12,1,0,0);
   label(open?proj.title:s.hits+' / 10',0,0,171,'Anton');ctx.restore();
   label(open?'0'+proj.stage+'   /   '+proj.lines[0]:s.score+' PTS     /     '+(s.hits>=7?'COURSE CLEAR':'TRY AGAIN'),93,1004,40,'Space','#90ffdf');
  }else{
   label(proj.title,84,977,63,'Anton','#fff8d7',530);
   ctx.textAlign='right';label(String(s.hits).padStart(2,'0')+' / 10',1824,974,56);
   const e=s.events.at(-1);
   if(e){const dt=t-e.tick/60;ctx.globalAlpha=1-ease(.38,.91,dt);label(e.hit?'+'+e.points:'MISS',1824,906,40,'Space',e.hit?'#88ffdf':'#ffd799')}
  }
  ctx.restore()
 }
}
