import * as T from '../node_modules/three/build/three.module.js'
import {PI,TAU,sin,cos,mix,ease,sat,random,surface,circle,grad,halo,type,grain,exp,sqrt,pow,abs} from './base.js';
const cream='#fff6d0',ink='#21174a';
function sliceArt(rng){
 const g=surface(768);g.translate(384,384);
 circle(g,0,0,384,'#ff7121');circle(g,0,0,357,'#ffe89a');circle(g,0,0,342,'#fff7ca');
 for(let i=0;i<10;i++){
  g.rotate(TAU/10);
  g.save();g.beginPath();g.moveTo(35,5);g.quadraticCurveTo(2,9,28,18);g.lineTo(237,172);g.quadraticCurveTo(267,196,289,163);g.arc(0,0,332,.51,.14,true);g.quadraticCurveTo(334,3,304,5);g.closePath();
  g.fillStyle=grad(g.createLinearGradient(80,0,255,140),[[0,'#e93312'],[.43,'#fb5f04'],[1,'#ffad18']]);g.fill();g.clip();
  for(let n=0;n<620;n++){
   let a=rng()*.65,d=rng()*333;g.save();g.rotate(a);
   g.fillStyle=['#fff89577','#a6110b40','#fa381777','#ffeb5040'][n%4];g.beginPath();g.ellipse(d,0,5+16*rng(),.8+rng()*3.4,rng()*.23,0,TAU);g.fill();g.restore()
  }
  g.restore()
 }
 for(let j=0;j<2000;j++){let a=rng()*TAU,d=350+rng()*33;circle(g,d*cos(a),d*sin(a),1.7,rng()<.5?'#ffed8c88':'#b9371225')}
 circle(g,0,0,25,'#fffadd');return g.canvas;
}
function label(p,rng){
 const g=surface(2048,1536);g.fillStyle=p.accent;g.fillRect(0,0,2048,1536);
 // Broad diagonals wrap around the back seam.
 for(let j=-1;j<3;j++){
  g.save();g.translate(2048*j,0);g.fillStyle='#ffca24';
  g.beginPath();g.moveTo(-220,120);g.lineTo(2150,1200);g.lineTo(2150,1630);g.lineTo(-220,450);g.fill();
  g.fillStyle='#fc3523';g.beginPath();g.moveTo(-120,1010);g.lineTo(1900,520);g.lineTo(1990,950);g.lineTo(-120,1310);g.fill();g.restore()
 }
 g.translate(1024,768);
 for(let i=0;i<86;i++){let x=(rng()-.5)*1850,y=(rng()-.5)*1200;circle(g,x,y,2+rng()*9,'#ffffdb75')}
 g.save();g.rotate(-.16);
 for(let [x,y,col] of [[8,40,ink],[0,18,cream]]) type(g,p.title,x,y,505,{face:'Anton',weight:400,track:-12,align:'center',color:col,width:724});
 g.restore();
 type(g,'S P A R K L I N G',0,-465,32,{color:ink,align:'center',width:460});
 type(g,p.lines[0],0,144,46,{color:ink,align:'center',width:547});
 g.save();g.translate(0,327);g.rotate(-.34);circle(g,0,0,124,cream);circle(g,0,0,108,ink);circle(g,0,0,99,'#ffba1f');
 for(let j=0;j<8;j++){g.rotate(PI/4);g.fillStyle=cream;g.fillRect(-5,-99,10,99)}
 circle(g,0,0,13,cream);g.restore();
 type(g,'330 mL    /    11.2 FL OZ',0,540,25,{color:cream,align:'center'});
 for(let side of [-1,1]){
  let x=side*728;type(g,p.title,x,-355,110,{align:'center',face:'Anton',weight:400,color:ink,width:360});
  for(let j=0;j<32;j++){g.fillStyle=ink;g.fillRect(x-137,-282+j*14,rng()*64+208,4)}
  g.fillStyle=cream;g.fillRect(x-100,240,200,114);for(let j=0;j<45;j++){g.fillStyle=ink;g.fillRect(x-92+j*4,251,1+rng()*2,93)}
 }
 return g.canvas;
}
function drops(rng){
 const g=surface(2048,1536);g.fillStyle='#808000';g.fillRect(0,0,2048,1536);
 for(let i=0;i<2350;i++){
   let x=rng()*2048,y=rng()*1536,r=1.4+pow(rng(),6)*13;
   if(abs(x-1024)<330&&abs(y-565)<200&&r>7)continue;
   g.save();g.translate(x,y);g.scale(1,1+rng()*.45);
   circle(g,0,0,r,grad(g.createLinearGradient(-r,0,r,0),[[0,'#0c80fa'],[1,'#f480fa']]));
   g.globalCompositeOperation='multiply';
   circle(g,0,0,r,grad(g.createLinearGradient(0,-r,0,r),[[0,'#fffffa'],[1,'#ff01fa']]));
   g.restore()
 }
 return g.canvas
}
function finish(img,normal,metal){
 return new T.ShaderMaterial({uniforms:{art:{value:img},drops:{value:normal},metal:{value:metal}},vertexShader:`
 varying vec2 vUV; varying vec3 N,V;
 void main(){vUV=uv;N=normalMatrix*normal;vec4 p=modelViewMatrix*vec4(position,1.);V=-p.xyz;gl_Position=projectionMatrix*p;}`,
 fragmentShader:`
 uniform sampler2D art,drops; uniform float metal; varying vec2 vUV;varying vec3 N,V;
 float stripe(float x,float s){return exp(-x*x/s);}
 void main(){
 vec3 ink=texture2D(art,vUV).rgb;
 vec3 drop=texture2D(drops,vUV).rgb;
 vec3 n=normalize(N);vec3 eye=normalize(V);
 float wet=drop.b*(1.-metal);
 n=normalize(n+vec3((drop.r-.5)*1.3,(drop.g-.25)*1.6,0.)*wet);
 vec3 ray=reflect(-eye,n);float x=ray.x;float y=ray.y;
 float f=pow(1.-max(dot(n,eye),0.),3.);
 float key=max(0.,dot(n,normalize(vec3(-.46,.62,.77))));
 vec3 base=mix(ink,vec3(.69,.68,.65),metal);
 vec3 tone=base*(.47+.66*key-.15*wet+.11*ray.z);
 float edge=stripe(x-.86+y*.35,.03)*.38+stripe(x+.73+y*.2,.09)*.27;
 float spec=.45*stripe(x-.93+y*.4,.002)+.32*stripe(x+.72+y*.2,.002);
 float studio=.42+.35*sin(x*6.+y*3.)+.23*cos(x*13.-y*4.);
 tone+=vec3(1.,.97,.88)*(edge+.6*f+spec*.22+wet*(spec+stripe(y-.57,.02)*.73));
 tone=mix(tone,vec3(studio+spec)*vec3(.98,.99,1.)+.29*key,metal*.84);
 gl_FragColor=vec4(tone,1.);}`});
}
export function create(p,s){
 const rng=random(p.seed),scrim=grain(p.seed,.085);
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
 renderer.setSize(1080*s,1920*s);
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(41,9/16,.1,90);
 cam.position.z=12;const can=new T.Group();scene.add(can);
 const texture=new T.CanvasTexture(label(p,rng)),wet=new T.CanvasTexture(drops(rng));
 const print=finish(texture,wet,0),al=finish(texture,wet,1);
 function mesh(geo,mat,x,y,z,parent=can){let ob=new T.Mesh(geo,mat);ob.position.set(x,y,z);parent.add(ob);return ob}
 function lathe(pts,mat){let geom=new T.LatheGeometry(pts.map(a=>new T.Vector2(...a)),128,-PI);const uv=geom.attributes.uv;
 for(let j=0;j<uv.count;j++)uv.setY(j,(geom.attributes.position.getY(j)+2.04)/4.08);
 return mesh(geom,mat,0,0,0)}
 lathe([[.84,-2.04],[.92,-1.97],[.984,-1.91],[1,-1.83],[1,1.71],[.988,1.8],[.965,1.85],[.877,1.969],[.86,2.04]],print);
 for(let a of [-1,1]){
  lathe([[.001,2.01],[.78,2.01],[.82,2.04],[.88,2.05],[.893,2.095],[.86,2.12],[.816,2.11],[.8,2.07],[.001,2.07]],al).scale.y=a;
  mesh(new T.TorusGeometry(.852,.047,16,128),al,0,2.074*a,0).rotation.x=PI/2
 }
 const hole=mesh(new T.CylinderGeometry(.3,.3,.016,52),new T.MeshBasicMaterial({color:0x423c41}),0,2.073,.405);hole.scale.z=.76;
 const pull=mesh(new T.TorusGeometry(.163,.059,12,48),al,0,2.116,-.136);pull.rotation.x=PI/2;pull.scale.y=1.92;
 mesh(new T.CylinderGeometry(.099,.11,.052,40),al,0,2.106,.063)
 const citrus=new T.CanvasTexture(sliceArt(rng));
 citrus.colorSpace=T.SRGBColorSpace;
 const face=new T.MeshBasicMaterial({map:citrus}),rind=new T.MeshStandardMaterial({color:0xff8220,roughness:.9});
 scene.add(new T.HemisphereLight(0xfff7c7,0xff7050,1.7));let key=new T.DirectionalLight(0xfffbe1,2.2);key.position.set(-5,8,3);scene.add(key);
 const fruits=[[-1.91,1.42,-.93,.87],[1.32,-1.78,1.12,.91],[2.02,1.38,-1.32,.62],[-2.12,-1.95,.4,.59]].map(([x,y,z,r])=>({x,y,z,r,obj:mesh(new T.CylinderGeometry(r,r,.2,80),[rind,face,face],x,y,z,scene)}));
 const soda=Array.from({length:160},()=>[rng()*1080,rng()*1920,3+28*pow(rng(),4),rng()*4]);
 const draw=(c,t)=>{
   // Hard cuts at each angle. The final beats settle into a pack shot.
   let shot=t<2?0:t<4?1:t<6?2:t<8?3:4;
   let tilt,spin,roll,z,y,x=0;
   if(shot===0){let k=ease(.18,1.35,t);tilt=mix(1.18,.18,k);spin=mix(-.65,.14,k);roll=mix(-.85,.21,k);x=-.78*(1-k);z=mix(5.74,3.15,k);y=mix(-.52,-.11,k)+.05*cos(t*5)}
   if(shot===1){let k=ease(2,4,t);tilt=-.04;spin=mix(-.62,.51,k);roll=-.29;z=6.05-.85*k;y=.29-.45*k}
   if(shot===2){let k=ease(4,6,t);tilt=.18-.37*k;spin=TAU*ease(4,5.33,t)-.13;roll=.35-.5*k;z=2.36-.65*sin(k*PI);y=.02+.1*sin(k*TAU)}
   if(shot===3){let k=ease(6,8,t);tilt=-.85+.99*k;spin=-.42+k*.69;roll=-.54+.39*k;z=4.51-2.33*k;y=.62-.79*k}
   if(shot===4){let k=t-8;tilt=.03-.09*sin(k*1.2);spin=.045+.14*cos(k*1.42);roll=.21-.074*sin(k*1.13);z=.16+.32*exp(-4*k)*cos(k*9);y=.08+.05*sin(k*2.8);x=-.16}
   can.rotation.set(tilt,spin,roll,'ZXY');can.position.set(x,y,z);
   let lift=.72*ease(.04,.34,t)-.52*ease(.35,.69,t);pull.rotation.x=PI/2+lift;pull.position.y=2.116+.19*sin(lift);pull.position.z=.054-.19*cos(lift);hole.visible=t>.085;const violet=shot===2||shot===0;
   c.fillStyle=grad(c.createLinearGradient(0,0,720,1880),violet?[[0,'#341254'],[.64,'#591789'],[1,'#220444']]:[[0,'#ffe26c'],[.5,'#ffbd13'],[1,p.accent]]);
   c.fillRect(0,0,1080,1920);
   halo(c,500,990,860,'#ffda756b');
   for(let i=0;i<fruits.length;i++){
    let {x,y,z,obj}=fruits[i];let f=shot===4?1+.12*sin(t*2):shot===2?1.12:1.65;
    obj.position.set(x*f+.16*sin(t*2+i),y+.34*cos(i+t*2),z+.22*sin(i+t));obj.rotation.set(1.06+.61*cos(t*1.5+i),.8*t+i,.61*sin(i*5+t*1.3))
   }
   if(shot===0||shot===2){
    c.save();c.translate(540,950);c.rotate(-.135);let shift=(t*157)%435;
    for(let i=-3;i<=3;i++){let msg=shot===0?p.title:p.lines[i%2===0?1:2];type(c,msg,0,435*i+shift,463,{align:'center',face:'Anton',weight:400,width:1150,color:i%2===0?'#ffb01d':cream})}c.restore()
   }
   if(shot===1||shot===3){
    for(let i=0;i<36;i++){let a=(i+.65*t)*TAU/36;c.save();c.translate(540,960);c.rotate(a);c.fillStyle='#fff59a6c';c.beginPath();c.moveTo(0,0);c.lineTo(1300,0);c.lineTo(1300,93);c.fill();c.restore()}
   }
   if(shot===4){
    let k=ease(8,8.32,t);c.save();c.translate(484,373-165*(1-k));c.rotate(-.065);
    type(c,p.lines[3],0,0,215,{align:'center',face:'Anton',weight:400,color:ink,width:821});c.restore()
   }
   for(let [a,b,r,q] of soda){
     let yy=2070-((b+2200+t*(91+r*3))%2220),xx=a+24*cos(t*2+q);
     c.beginPath();c.arc(xx,yy,r,0,TAU);c.lineWidth=1.4;c.strokeStyle='#fffee86f';c.stroke();circle(c,xx-r*.27,yy-.48*r,1+.18*r,'#fff9dac0')
   }
   renderer.render(scene,cam);c.drawImage(renderer.domElement,0,0,1080,1920);
   if(shot===4){
    let k=ease(8.18,8.53,t);c.save();c.translate(477,1360+(1-k)*165);c.rotate(-.089);
    c.fillStyle=ink;c.fillRect(-420,-100,840,186);
    type(c,p.lines[4],0,43,142,{face:'Anton',weight:400,color:cream,width:755,align:'center'});c.restore();
    type(c,p.lines[0],467,1612,37,{color:ink,align:'center',track:6,width:740})
   }
   scrim(c,1080,1920);
 }
 draw.dispose=()=>{
   scene.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material)for(let m of [o.material].flat())m.dispose()});
   texture.dispose();wet.dispose();citrus.dispose();renderer.dispose();renderer.forceContextLoss()
 };
 return draw
}
