// Sunwake • one seascape shared by the game and the film. +Y up, -Z ahead.
import * as T from '../node_modules/three/build/three.module.js'
import {gateData} from './flight-data.js'
import {random,ease,mix} from './base.js'
const pi=Math.PI,tau=2*pi,{sin,cos}=Math;
const paper=0xfff1ce,red=0xe74323,gold=0xffac18,teal=0x007f87,dark=0x123049,ice=0x3af8dd;
const v=(...a)=>new T.Vector3(...a);
const skyVertex=`varying vec3 wp;void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const skyFragment=`varying vec3 wp;uniform vec3 sun;
void main(){
 vec3 d=normalize(wp-cameraPosition);float y=max(d.y,0.);
 vec3 c=mix(vec3(1.,.79,.57),vec3(.31,.78,.86),smoothstep(.0,.28,y));
 c=mix(c,vec3(.075,.33,.63),smoothstep(.14,.69,y));
 float r=length(sun-d);
 c+=vec3(.62,.265,.048)*exp(-5.*r)+vec3(.81,.44,.14)*exp(-17.*r);
 c=mix(c,vec3(1.,1.,.85),1.-smoothstep(.070,.072,r));gl_FragColor=vec4(c,1.);
}`;
const seaFragment=`varying vec3 wp;uniform vec3 sun;uniform float time;
float h(vec2 a){vec3 b=fract(vec3(a.xyx)*.1031);b+=dot(b,b.yzx+33.33);return fract((b.x+b.y)*b.z);}
float noise(vec2 p){
 vec2 id=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h(id),h(id+vec2(1,0)),f.x),mix(h(id+vec2(0,1)),h(id+1.),f.x),f.y);
}
void main(){
 vec3 v=wp-cameraPosition;float r=length(v);vec2 p=wp.xz;
 vec2 a=vec2(.33*p.x+p.y*.055,p.y*1.5+time*.75);
 float w=noise(a)+.52*noise(a*2.43+time*.57)+.15*noise(a*6.7);
 float n=noise(p*.06+time*.036);float glint=abs(normalize(v).x-sun.x+.083*(w-.75));
 vec3 c=mix(vec3(.006,.37,.53),vec3(.09,.87,.78),smoothstep(.0,.96,n));
 c=mix(c,vec3(.25,.68,.78),smoothstep(15.,150.,r));
 c+=vec3(.14,.19,.17)*(w-.72);
 c+=vec3(.46,.38,.28)*smoothstep(1.17,1.28,w)*(1.-smoothstep(7.,80.,r));
 c+=vec3(1.,.56,.21)*exp(-7.*glint)*smoothstep(12.,60.,r)*(.21+w*.64);
 c+=vec3(1.,.94,.75)*exp(-14.*glint)*smoothstep(.85,.98,w);
 c=mix(c,vec3(1.,.85,.63),smoothstep(70.,238.,r)*.92);gl_FragColor=vec4(c,1.);
}`;
// Batch repeated objects into one draw per shape and shading model.
export function world(canvas,config){
 const rng=random(config.seed),choose=a=>a[Math.floor(rng()*a.length)],range=(a,b)=>a+rng()*(b-a)
 const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(54,1,.12,480);
 scene.fog=new T.FogExp2(0xffdfb3,.0101);
 const light=new T.HemisphereLight(0xfffafa,0x87bbc4,1.93);scene.add(light)
 const key=new T.DirectionalLight(0xffedd4,2.35);key.position.set(6,10,-4);scene.add(key)
 const side=new T.DirectionalLight(0xfff4ef,.51);side.position.set(-5,1,6);scene.add(side)
 const sun=v(.31,.164,-1).normalize();
 const sky=new T.Mesh(new T.SphereGeometry(330,36,20),new T.ShaderMaterial({vertexShader:skyVertex,fragmentShader:skyFragment,depthWrite:false,side:T.BackSide,uniforms:{sun:{value:sun}}}));sky.renderOrder=-9;scene.add(sky);
 const water=new T.Mesh(new T.PlaneGeometry(800,800).rotateX(-pi/2),new T.ShaderMaterial({vertexShader:skyVertex,fragmentShader:seaFragment,uniforms:{time:{value:0},sun:{value:sun}}}));scene.add(water);
 const gate=new T.BufferGeometry();gate.setIndex(gateData.indices);
 for(let [k,a] of [['position',gateData.positions],['normal',gateData.normals]])gate.setAttribute(k,new T.Float32BufferAttribute(a,3));
 const shapes={box:new T.BoxGeometry(),egg:new T.SphereGeometry(1,18,11),rock:new T.DodecahedronGeometry(1,0),cloud:new T.IcosahedronGeometry(1,1),cyl:new T.CylinderGeometry(1,1,1,16),pot:new T.CylinderGeometry(.69,1,1,10),cone:new T.ConeGeometry(1,1,12),rim:new T.TorusGeometry(1,.024,7,56),pipe:new T.TorusGeometry(1,.052,7,56),disc:new T.CircleGeometry(1,40).rotateX(-pi/2),gate};
 const mats={lit:new T.MeshLambertMaterial({side:T.DoubleSide}),flat:new T.MeshBasicMaterial({side:T.DoubleSide}),gloss:new T.MeshPhongMaterial({shininess:37,specular:0x756c68}),shadow:new T.MeshBasicMaterial({transparent:true,opacity:.26,depthWrite:false}),trail:new T.MeshBasicMaterial({transparent:true,opacity:.49,depthWrite:false,side:T.DoubleSide})};
 function group(parent=scene){const g=new T.Group();parent.add(g);return g}
 function batch(parent,paint){
  const bins={},o=new T.Object3D;
  function part(shape,color,x,y,z,a,b,c,rx=0,ry=0,rz=0,mat='lit'){
   const id=shape+' '+mat,list=bins[id]??=[];
   o.position.set(x,y,z);o.rotation.set(rx,ry,rz,'YXZ');o.scale.set(a,b,c);o.updateMatrix();
   list.push([o.matrix.clone(),new T.Color(color)]);
  }
  paint(part);
  for(const [id,items] of Object.entries(bins)){
   const [shape,mat]=id.split(' '),draw=new T.InstancedMesh(shapes[shape],mats[mat],items.length);
   items.forEach(([m,col],i)=>{draw.setMatrixAt(i,m);draw.setColorAt(i,col)});parent.add(draw)
  }
 }
 const flyer=group(),prop=group(flyer),accent=config.accent;
 // Streamlined, twin-float Schneider racer with elliptical tips and an inline engine.
 batch(flyer,(p)=>{
  p('egg',accent,0,0,-.13,.36,.396,1.69,0,0,0,'gloss');
  p('egg',paper,0,-.101,-.01,.363,.32,1.52);
  p('egg',accent,0,.036,.89,.219,.236,1.17);
  p('egg',dark,0,.353,-.19,.24,.31,.60,0,0,0,'gloss');
  p('egg',0x23708a,0,.408,-.206,.236,.275,.56,0,0,0,'gloss');
  p('egg',0x8df6ed,.071,.568,-.231,.119,.112,.37,0,0,0,'gloss');
  p('egg',paper,0,.422,-.038,.25,.295,.035);
  p('cyl',0x283944,0,.008,-1.377,.307,.19,.307,pi/2);
  p('cyl',paper,0,.008,-1.491,.28,.08,.28,pi/2);
  p('egg',gold,0,0,-1.638,.2,.2,.234,0,0,0,'gloss');
  p('egg',accent,0,.376,1.575,.061,.62,.376,-.46);
  p('egg',paper,0,.644,1.719,.067,.068,.31,-.12);
  p('egg',dark,0,.792,1.797,.064,.084,.232);
  for(const s of [-1,1]){
   p('egg',accent,s*1.14,-.043,-.35,1.57,.105,.53,0,-s*.126,s*.029,'gloss');
   p('egg',paper,s*1.77,-.018,-.264,.208,.111,.489,0,-s*.126,s*.029);
   p('egg',dark,s*1.558,-.019,-.297,.068,.115,.521,0,-s*.124,s*.029);
   p('egg',paper,s*2.36,.009,-.19,.183,.083,.324,0,-s*.09);
   p('egg',teal,s*2.595,.014,-.138,.103,.06,.213);
   p('egg',accent,s*.49,.051,1.45,.72,.065,.286,0,-s*.26);
   p('egg',paper,s*.916,.059,1.55,.115,.074,.227,0,-s*.26);
   p('egg',dark,s*.784,-.836,-.21,.174,.172,1.347,.035);
   p('egg',paper,s*.784,-.778,-.252,.178,.133,1.327,.033);
   p('egg',accent,s*.784,-.716,-.27,.17,.112,1.26,.03);
   for(const z of [-.64,.12]){
    p('cyl',dark,.673*s,-.364,z,.036,.89,.036,0,0,.34*s);
    p('cyl',paper,.948*s,-.37,z,.029,.817,.029,0,0,-.46*s);
   }
   for(let j=0;j<5;j++)p('box',dark,s*(.273+j*.015),.136,-1.076+j*.095,.047,.095,.055,0,0,-s*.38)
   p('egg',s>0?ice:red,s*2.69,.033,-.128,.049,.048,.06,0,0,0,'flat');
  }
 });
 prop.position.z=-1.55;
 batch(prop,p=>{for(let j=0;j<3;j++){
  const a=j*tau/3;p('egg',dark,.602*cos(a),.602*sin(a),0,.518,.067,.038,0,0,a);
  p('egg',gold,1.04*cos(a),1.04*sin(a),0,.077,.042,.04,0,0,a)
 }});
 const shade=group();batch(shade,p=>{
  p('disc',0x00344c,0,.05,0,2.48,1,.43,0,0,0,'shadow');
  p('disc',0x00344c,0,.051,.27,.486,1,1.62,0,0,0,'shadow');
 });
 const clouds=group();
 batch(clouds,p=>{
  for(let i=0;i<39;i++){
   const x=range(-2.7,2.7),r=range(128,175),y=range(11,51),cx=sin(x)*r,cz=-cos(x)*r;
   if(Math.abs(x-.3)<.24&&y<38)continue;
   for(let k=-3;k<=3;k++){
    let h=range(2,6.3)*(1-.18*Math.abs(k));p('cloud',0xfff6d9,cx+k*4,y+h*.51,cz,6,h,5,0,0,0,'flat');
   }
  }
 });
 const terrain=group();
 function palm(p,x,y,z,h){
  p('pot',0x7f4635,x,y+h*.46,z,.16,h,.16,0,0,.12)
  for(let j=0;j<8;j++){
   let a=j*pi/4+.6;
   p('rock',choose([0x037965,0x299c5e,0x6dbc45]),x-.055*h+cos(a)*h*.22,y+h+.31*sin(j*4),z-sin(a)*h*.22,h*.38,.13,h*.105,0,a,.23*cos(a*3));
  }
 }
 function tower(p,x,y,z){
  p('pot',paper,x,y+4,z,1.88,8,1.88);
  for(let i=0;i<2;i++)p('pot',red,x,y+2.37+i*3.09,z,1.86-i*.177,1.61,1.86-i*.177)
  p('cyl',dark,x,y+8.08,z,1.91,.27,1.91);p('cyl',teal,x,y+8.93,z,1.17,1.57,1.17);
  p('cyl',0xffec81,x,y+8.98,z,1.205,.79,1.205,0,0,0,'flat');
  for(let a=0;a<tau;a+=pi/4)p('cyl',dark,x+1.22*cos(a),y+9,z+1.22*sin(a),.057,1.6,.057);
  p('cone',red,x,y+10.48,z,1.77,1.61,1.77);p('cyl',dark,x,y+11.52,z,.064,1.23,.064)
 }
 batch(terrain,p=>{
  for(let i=-3;i<26;i++)for(const s of [-1,1]){
   const z=-i*29+range(-6,6),x=s*range(25,44),w=range(8,13),h=range(4,14);
   for(let k=0;k<3;k++){
    let r=range(8,21);p('rock',choose([0x26627c,0x447e89,0x3f657e]),x+s*(20+k*14),r*.32,z-9*k,range(13,21),r*1.47,range(14,23),0,r,.25);
   }
   p('disc',0x8df8d8,x,.014,z,w*1.42,1,w*1.76,0,0,0,'flat');
   p('rock',0xf9dba1,x,.06,z,w*1.31,2,w*1.62);
   for(let k=0;k<4;k++){
    let dx=k==0?0:range(-w*.61,w*.61),dz=range(-9,9),r=range(3,6.8),high=h*range(.47,1.11);
    p('pot',choose([0x904e41,0xc36946,0xd48855,0xb65f40]),x+dx,high*.37,z+dz,r,high,r,0,0,.12);
    p('rock',0x539847,x+dx,high*.87,z+dz,r*.86,1.24,r*.86)
   }
   if((i+(s<0?1:0))%4===0)tower(p,x-w*.78*s,1.13,z);
   else for(let k=0;k<3;k++)palm(p,x-s*w*range(.63,.99),1.13,z+k*3,range(2.7,5.3));
   if(i%2===0){
    let bx=range(11.45,15.7)*s,bz=z-11;
    p('egg',paper,bx,.33,bz,1.06,.52,2.8);p('box',dark,bx,3.04,bz,.08,5.73,.08)
    p('cone',i%4?gold:paper,bx,3.46,bz,1.58,5,1.58,0,.131,.17)
   }
  }
  for(let i=0;i<172;i++){
   const z=6-i*4,x=(i%2?1:-1)*10.8;
   p('pot',i%2?red:teal,x,.36,z,.48,.88,.48);p('cyl',paper,x,.53,z,.478,.19,.478);
   p('disc',0xbaeee3,x,.032,z,.84,1,.84,0,0,0,'flat');
  }
 });
 const hoops=Array.from({length:6},(_,i)=>{
  const root=group();
  batch(root,p=>{
   p('gate',dark,0,0,0,1,1,1);
   p('rim',paper,0,0,.26,3.094,3.094,3.094,0,0,0,'flat');
   p('rim',ice,0,0,.32,3.01,3.01,3.01,0,0,0,'flat');
   for(let j=0;j<16;j++){
    let a=tau*j/16+pi/16;
    p('box',j%4===0?paper:gold,3.32*cos(a),3.32*sin(a),.256,1.1,.288,.084,0,0,a+pi/2,'flat')
   }
   for(const s of [-1,1]){
    p('cyl',dark,2.63*s,-2.96,0,.138,2.12,.138);
    p('cyl',gold,2.63*s,-3.42,0,.474,.61,.474);
    p('disc',paper,2.63*s,-3.57,0,.76,1,.76,0,0,0,'flat');
    for(let k of [-1,1])p('box',ice,4.05*s,.24*k,.15,.18,.72,.149,0,0,-s*k*.86,'flat')
   }
  });
  return root;
 });
 const spark=new T.InstancedMesh(shapes.box,mats.flat,20),tmp=new T.Object3D();spark.frustumCulled=false;scene.add(spark);
 for(let j=0;j<20;j++)spark.setColorAt(j,new T.Color([ice,gold,paper][j%3]));
 const trails=Array.from({length:2},()=>{let geom=new T.BufferGeometry();let b=new T.BufferAttribute(new Float32Array(42*3),3);
  geom.setAttribute('position',b);let index=[];for(let i=0;i<40;i+=2)index.push(i,i+1,i+2,i+1,i+3,i+2);geom.setIndex(index);
  let m=new T.Mesh(geom,mats.trail);m.frustumCulled=false;scene.add(m);return b;
 });
 const birds=group();
 batch(birds,p=>{for(let j=0;j<9;j++)for(let s of [-1,1]){
  p('egg',0xfffdf2,2.1*j-8+s*.456,sin(j*8),cos(j*4)*4,.57,.06,.116,0,0,.22*s)
 }})
 function draw(s,mode='fly',time=s.tick/60){
  const {course,x,bank}=s,t=s.tick/60,z=-t*course.speed,y=3.64+sin(t*3.68)*.09;
  const idle=mode==='title',cine=mode==='film',portrait=canvas.height>canvas.width;
  if(idle)time=time||0;
  flyer.position.set(x,y,z);flyer.rotation.set(.038+.025*sin(time*4),-bank*.24,-bank*.71);
  shade.position.set(x,0,z);shade.rotation.y=flyer.rotation.y;
  prop.rotation.z=time*93;
  for(let h=0;h<2;h++){
   const wing=(h?1:-1)*2.58,b=trails[h];
   for(let i=0;i<=20;i++)for(let k=0;k<2;k++){
    const t0=i/20;
    b.setXYZ(i*2+k,x+wing*cos(bank*.71)-bank*t0*3+.092*(k-.5)*(1-t0),y+.03-wing*sin(bank*.71)*(1-.45*t0)+.07*sin(time*8-t0*5),z+.036+t0*5.7);
   }b.needsUpdate=true;
  }
  birds.position.set(-6+15*sin(time*.46),10+2*sin(time),z-43-17*cos(.49*time));
  for(let j=0;j<hoops.length;j++){
   let g=course.gates[s.next+j],hoop=hoops[j];hoop.visible=!!g;
   if(g)hoop.position.set(g.x,3.64,-g.tick/60*course.speed);
  }
  const e=s.events.at(-1),age=e?t-e.tick/60:99;
  spark.visible=age<1.28&&e.hit;
  if(spark.visible){
   const f=Math.min(60,Math.floor(age*30+.0001)),poses=gateData.frames[Math.max(0,f)];
   for(let j=0;j<20;j++){
    let [a,b,c,d,u,w,r]=poses[j];tmp.position.set(a+e.x,b,-e.tick/60*course.speed+c);
    tmp.quaternion.set(d,u,w,r);
    tmp.scale.set(.18,.38,.18).multiplyScalar(1-ease(.86,1.28,age));tmp.updateMatrix();spark.setMatrixAt(j,tmp.matrix)
   }spark.instanceMatrix.needsUpdate=true;
  }
  const width=canvas.width,height=canvas.height,aspect=width/height;renderer.setViewport(0,0,width,height);
  let zoom=aspect<1?Math.min(1.75,1/aspect):1;
  let eye=v(x*.87,6.19,z+9.08*zoom),target=v(x*.9,3.43,z-6.6),roll=-bank*.05,fov=aspect<1?59:51;
  if(idle){
   const a=.91+.12*sin(time*.44),r=portrait?12.8:6.88;
   eye=v(x+sin(a)*r,5.5+.4*sin(time*.7),z+cos(a)*r);
   target=v(x-(portrait?.04:1.32),portrait?4.19:3.96,z+(portrait?-.1:1.46));
   roll=.071;fov=portrait?53:51;
  }else if(cine){
   if(t<2){
    const a=-1.51+1.35*ease(-.7,2.26,t);
    eye=v(x+sin(a)*7.1,4.83+.61*t,z+cos(a)*7.1);
    target=v(x,y+.21,z-.35);roll=-.122+.06*t;fov=44;
   }else if(t>=5.07&&t<7.84){
    eye=v(x+6.8-1.42*(t-5),4.7+.96*(t-5),z+3.4+1.42*(t-5));target=v(x-.96,y,z-1.93);roll=-.19;
   }else if(t>=9.36&&t<12.08){
    eye=v(x-1.1,16.4-2.85*(t-9.36),z+4.06);target=v(x,y,z-2.06);roll=.37-.29*(t-9.36)
   }else if(t>=14.98&&t<17.46){
    eye=v(x-5.91,3.02+1.33*(t-15),z-4.9+1.11*(t-15));target=v(x,y,z+.13);roll=.081;fov=40
   }else if(t>=21){
    const a=1.53*ease(21,24.6,t);
    eye=v(x+7.43*sin(a),5.8+1.5*(t-21),z+8.01*cos(a));target=v(x,y,z-.42);roll=.09*t-1.9;
   }
  }
  cam.aspect=aspect;cam.fov=fov;cam.updateProjectionMatrix();cam.position.copy(eye);cam.lookAt(target);cam.rotateZ(roll);
  cam.updateMatrixWorld();sky.position.copy(cam.position);clouds.position.z=z;water.position.z=z;
  water.material.uniforms.time.value=time;
  renderer.render(scene,cam);
  const g=course.gates[s.next],p=g?v(g.x,3.64,-g.tick/60*course.speed).project(cam):null;
  return {draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,aim:p?[(p.x+1)/2,(1-p.y)/2]:null};
 }
 return {draw};
}
