const el=id=>document.getElementById(id),scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,180);
const renderer=new T.WebGLRenderer({canvas:el('yard'),alpha:true,antialias:true});
const vec=(...a)=>new T.Vector3(...a);
cam.position.set(10,38,28);cam.lookAt(0,0,0);
scene.add(new T.HemisphereLight(0xffe1fd,0xab71ee,1.64));
const key=new T.DirectionalLight(0xffccac,2.24);key.position.set(-6,13,4);scene.add(key);
const fill=new T.DirectionalLight(0x6fbbff,2.25);fill.position.set(8,6,-9);scene.add(fill);
const box=new T.BoxGeometry(),drum=new T.CylinderGeometry(.5,.5,1,24),orb=new T.SphereGeometry(.5,16,9),materials=new Map();
function part(parent,geom,c,x,y,z,w,h,d,lit=true){
 const name=c+'-'+lit;
 if(!materials.has(name))materials.set(name,lit?new T.MeshStandardMaterial({color:c,roughness:.66}):new T.MeshBasicMaterial({color:c}));
 const m=new T.Mesh(geom,materials.get(name));m.position.set(x,y,z);m.scale.set(w,h,d);parent.add(m);return m
}
const dark=0x211c48,blue=0x4a427c,aqua=0x7dffdf,yellow=0xffd365,pink=0xff5d95,cream=0xffefd3;
part(scene,box,dark,0,-.78,0,18.48,1.22,18.48);
part(scene,box,0xa780ff,0,-.27,0,18.53,.08,18.53,false);
part(scene,box,0x504b8e,0,-.125,0,18.42,.22,18.42);
for(let x=-8;x<=8;x+=2)for(let z=-8;z<=8;z+=2){
 part(scene,box,((x+z)%4)?0x504389:0x584990,x,.006,z,1.96,.065,1.96);
 part(scene,drum,0x9484d1,x-.8,.05,z-.8,.09,.015,.09,false)
}
for(let i=0;i<4;i++)for(let j=-1;j<=1;j+=2){
 const x=(i*4-6);
 part(scene,box,aqua,x,.15,9.1*j,2.5,.08,.07,false);
 part(scene,box,pink,9.1*j,.15,x,.07,.08,2.5,false)
}
for(const [a,b,c,d] of data.walls){
 const x=(a+c)/2,z=(b+d)/2;
 part(scene,box,dark,x,.75,z,c-a,1.45,d-b);
 part(scene,box,pink,x,1.31,z,c-a+.04,.1,d-b+.04,false);
 for(let i=b+1;i<d;i+=2){
  part(scene,box,blue,x,1.59,i,2.01,.3,1.9);
  part(scene,box,0x2a214e,x,1.76,i,1.46,.06,1.44);
  for(let k=-1;k<=1;k++)part(scene,box,0x966abd,x,1.8,i+.36*k,1.05,.03,.14)
 }
}
const lamps=data.sites.map(([x,z],i)=>{
 part(scene,drum,dark,x,.17,z,1.8,.3,1.8);
 const plate=part(scene,drum,i?yellow:aqua,x,.34,z,1.55,.07,1.55,false);
 part(scene,drum,blue,x,.39,z,1.17,.06,1.17);
 const gem=part(scene,new T.OctahedronGeometry(.5),yellow,x,1.3,z,.95,1.33,.95,false);
 gem.visible=!!i;return {gem,plate}
});
const bot=new T.Group();scene.add(bot);
const shell=new T.BufferGeometry();
for(const [k,a] of [['position',data.hull.points],['normal',data.hull.normals]])shell.setAttribute(k,new T.Float32BufferAttribute(a,3));
part(bot,shell,cream,0,1.24,0,1.22,1.06,1.22);
part(bot,orb,dark,0,1.24,.416,1.05,.65,.37);
part(bot,box,pink,0,.71,0,.75,.48,.59);
part(bot,drum,cream,0,1.87,0,.05,.55,.05);
part(bot,orb,pink,0,2.13,0,.25,.25,.25,false);
const legs=[-1,1].map(s=>{
 part(bot,orb,aqua,s*.186,1.27,.59,.105,.235,.055,false);
 part(bot,orb,cream,s*.53,.73,0,.265,.52,.32);
 return part(bot,orb,dark,s*.24,.4,0,.37,.41,.51)
});
const shadow=part(scene,drum,dark,0,.09,0,1.45,.017,1.23,false);
const particles=Array.from({length:26},(_,i)=>part(scene,box,[pink,aqua,yellow][i%3],0,0,0,.13,.13,.13,false));
const beads=Array.from({length:52},()=>part(scene,orb,cream,0,0,0,.115,.115,.115,false));
const length=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
function cost(path){return Math.round(path.slice(1).reduce((n,b,i)=>n+length(b,path[i]),0))}
function point(p,d){
 for(let i=1;i<p.length;i++){
  const a=p[i-1],b=p[i],l=length(a,b);
  if(d<l)return a.map((v,k)=>v+(b[k]-v)*d/l);
  d-=l;
 }
 return p.at(-1)
}
let at,visited,energy,path,to,distance,start,arrival=-1e3,muted=false,buttons=[];
function hint(p=[]){
 beads.forEach((m,i)=>{m.visible=!!p.length&&i*.46<cost(p);if(m.visible){const [x,z]=point(p,i*.46);m.position.set(x,.34,z)}})
}
function status(text,cls=''){
 el('msg').textContent=text;el('msg').className=cls;document.body.dataset.phase=cls||'select'
}
function position(){
 const w=innerWidth,h=innerHeight,tall=w<=h;
 renderer.setPixelRatio(Math.min(1.7,devicePixelRatio));renderer.setSize(w,h,false);
 const scale=Math.min(w*(tall?.95:.68)/24,h*(tall?.56:.795)/21);
 const cx=w*(tall?.5:.64),cy=h*(tall?.55:.505);
 Object.assign(cam,{left:-cx/scale,right:(w-cx)/scale,top:cy/scale,bottom:-(h-cy)/scale});
 cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
 for(const [i,b] of buttons){
  const [x,z]=data.sites[i],p=vec(x,3.5,z).project(cam);
  b.style.left=(p.x+1)*w/2+'px';b.style.top=(1-p.y)*h/2+'px';
 }
}
function update(){
 el('pads').replaceChildren();buttons=[];
 el('power').textContent=energy;document.querySelector('meter').value=energy;
 el('count').textContent=(visited.size-1)+' / 6 online';
 for(let [i,l] of lamps.entries()){
  l.gem.visible=!visited.has(i);l.plate.material=lamps[0].plate.material;
  if(!visited.has(i))l.plate.material=materials.get(yellow+'-false');
 }
 if(path){status('In transit','moving');return}
 if(visited.size===7){status('Grid online  /  '+energy+' left','win');return}
 if(!data.sites.some((_,i)=>!visited.has(i)&&cost(data.routes[at][i])<=energy)){
  status('Out of range  /  Retry','loss');return
 }
 status('Choose your next beacon');
 for(let i=1;i<=6;i++)if(!visited.has(i)){
  const b=document.createElement('button'),p=data.routes[at][i],price=cost(p);
  b.dataset.n=i;b.textContent=price;b.setAttribute('aria-label','Beacon '+i+', costs '+price);
  if(price>energy){b.className='dim';b.disabled=true}
  b.onpointerenter=b.onfocus=()=>hint(p);b.onpointerleave=b.onblur=()=>hint();
  b.onclick=()=>{
   if(path||price>energy||visited.has(i))return;
   if(!muted){el('sfx').currentTime=0;el('sfx').play().catch(()=>{})}
   path=p;energy-=price;to=i;start=null;distance=0;update();hint(p);
  };
  el('pads').appendChild(b);buttons.push([i,b])
 }
 position()
}
function reset(){
 at=0;visited=new Set([0]);path=null;energy=48;arrival=-1e3;bot.rotation.y=.65;hint();update()
}
el('reset').onclick=reset;
el('mute').onclick=()=>{muted=!muted;el('mute').textContent=muted?'Sound off':'Sound on';el('mute').setAttribute('aria-pressed',String(!muted))};
addEventListener('resize',position);
function draw(ms){
 let t=ms*.001,pos=data.sites[at];
 if(path){
  start??=t;distance=(t-start)*10;pos=point(path,distance);
  if(pos===path.at(-1)){arrival=t;at=to;visited.add(at);path=null;hint();update()}
  else{const next=point(path,distance+.2);bot.rotation.y=Math.atan2(next[0]-pos[0],next[1]-pos[1])}
 }
 const age=t-arrival,phase=data.states[path?15:age<.17?1:3];
 const stride=phase==='RUN'?Math.sin(t*25):0;
 bot.position.set(pos[0],.25+Math.abs(stride)*.18+.047*Math.sin(t*4)-(phase==='JUMP_LAND'?.1:0),pos[1]);
 shadow.position.set(pos[0],.069,pos[1]);legs[0].position.z=.27*stride;legs[1].position.z=-.27*stride;
 for(const {gem} of lamps){gem.rotation.y=t*2.1;gem.position.y=1.15+.15*Math.sin(4*t)}
 const f=data.burst[Math.floor(age*30)]||[];
 particles.forEach((m,i)=>{m.visible=!!f[i];if(m.visible){
  const [x,y,z]=f[i];m.position.set(data.sites[at][0]+x,1.6+y+age,data.sites[at][1]+z);m.rotation.set(t*7,t*8,t*5)
 }});
 renderer.render(scene,cam);requestAnimationFrame(draw)
}
reset();requestAnimationFrame(draw)
