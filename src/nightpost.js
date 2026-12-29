import {PerspectiveCamera,Vector3} from '../node_modules/three/build/three.core.js'
import {PI,TAU,sin,cos,mix,ease,visible,sat,random,grad,circle,halo,type,grain,pow,abs,exp} from './base.js'
const snow='#fff7db',mint='#a7dbd1',deep='#122340',gold='#ffb332',cream='#fff3b4';
function shape(c,ink,pts,stroke=null,l=1){
 c.beginPath();for(let [x,y] of pts)c.lineTo(x,y);c.closePath();c.fillStyle=ink;c.fill();
 if(stroke){c.strokeStyle=stroke;c.lineWidth=l;c.stroke()}
}
function folded(c,ink,pts,opt=1){
 c.save();c.shadowColor='#07142d6b';c.shadowBlur=9*opt;c.shadowOffsetX=6*opt;c.shadowOffsetY=6*opt;
 shape(c,ink,pts,'#fff5ce91',1.5);c.restore()
}
function box(c,x,y,w,h,col,r=0){
 c.fillStyle=col;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()
}
function diamond(c,x,y,r,color){
 shape(c,color,[[x-r,y],[x-.19*r,y-.2*r],[x,y-r*1.6],[x+.18*r,y-.2*r],[x+r,y],[x+.19*r,y+.2*r],[x,y+r*1.6],[x-.19*r,y+.2*r]])
}
function tree(c,h,i){
 c.save();c.scale(h/220,h/220);box(c,-7,-53,14,53,'#773f36');
 for(let j=0;j<3;j++){
   let w=76-j*14,y=-35-j*46,a=y-93;
   folded(c,['#115566','#1b726a','#008683'][i%3],[[-w,y],[0,a],[w,y]],.5);
   shape(c,'#0b234b70',[[0,a],[w,y],[0,y+8]]);
   let d=w*.88,Y=y-18;
   folded(c,i%4===1?mint:snow,[[-d,Y],[0,a-9],[d,Y],[d*.5,Y-4],[d*.38,Y-13],[0,Y-6],[-d*.34,Y-14],[-d*.61,Y-8]],.4);
   shape(c,'#5797aa5c',[[0,a-7],[d,Y],[d*.5,Y-4],[d*.38,Y-13],[0,Y-6]]);
 }
 c.restore()
}
function windowPane(c,x,y,on,w=23,h=34){
 box(c,x-4,y-4,w+8,h+8,'#172941');box(c,x,y,w,h,on?'#ffb62e':'#497587');
 if(on){box(c,x,y+4,w,h-4,cream);halo(c,x+w*.5,y+h*.5,w*2.6,'#ffc75088')}
 box(c,x+w*.5-1.3,y,2.6,h,'#84452f');box(c,x,y+h*.5,w,2.4,'#84452f');box(c,x-5,y+h,w+10,4,snow)
}
function house(c,s,on,accent,i){
 c.save();c.scale(s,s);
 box(c,36,-199,21,70,'#b45036');box(c,31,-200,31,9,snow,3);
 folded(c,'#852d36',[[60,-113],[101,-130],[101,-10],[60,0]]);
 folded(c,[accent,'#e69335','#df6333','#e6b462'][i%4],[[-66,0],[-66,-114],[0,-185],[66,-114],[66,0]]);
 shape(c,'#6c152758',[[-63,-98],[0,-160],[65,-97],[65,-122],[0,-182],[-65,-118]]);
 folded(c,'#163955',[[0,-185],[44,-199],[119,-132],[71,-111]]);
 folded(c,mint,[[0,-191],[48,-202],[120,-133],[71,-116]]);
 folded(c,snow,[[-84,-112],[-2,-195],[5,-195],[85,-116],[75,-106],[0,-175],[-74,-102]]);
 box(c,-14,-61,28,61,deep,4);circle(c,6,-29,3,gold);
 windowPane(c,-50,-86,on);windowPane(c,26,-86,on);windowPane(c,76,-90,on,14,28);windowPane(c,-10,-133,on,20,23);
 box(c,-72,-9,140,10,snow,4);c.restore()
}
function letter(c,x,y,s,angle,red){
 c.save();c.translate(x,y);c.rotate(angle);c.scale(s,s);
 folded(c,snow,[[-45,-31],[45,-31],[45,31],[-45,31]]);
 shape(c,'#e1b886',[[-45,-31],[0,13],[45,-31]]);
 shape(c,'#ffedbd',[[-45,-31],[0,4],[45,-31]]);
 circle(c,0,4,10,red);circle(c,-2,2,3,'#ffb550');c.restore()
}
function train(c,t,p){
 let x=loc(t);
 c.save();c.translate(x,-147);c.scale(1,-1);
 for(let i=3;i>=1;i--){
  let u=-203-i*231,col=i===1?'#d85726':i===2?'#206165':p.accent;
  box(c,u+33,-21,220,9,deep);
  folded(c,col,[[u,-122],[u+211,-122],[u+211,-24],[u,-24]]);
  box(c,u,-47,210,6,gold);box(c,u-8,-137,227,19,deep,8);box(c,u-5,-141,222,9,snow,4);
  if(i===1){letter(c,u+105,-87,.91,0,p.accent);windowPane(c,u+14,-108,true,20,42);windowPane(c,u+176,-108,true,20,42)}
  else for(let k=0;k<5;k++)windowPane(c,u+13+40*k,-106,true,25,41);
  for(let a of [34,174])wheel(c,u+a,21,x);
 }
 box(c,-225,-39,254,19,deep);
 box(c,-200,-155,94,115,p.accent,5);windowPane(c,-181,-137,true,50,55);box(c,-215,-169,119,19,deep,7);box(c,-213,-172,117,7,snow,4);
 box(c,-104,-108,119,66,deep,15);box(c,-98,-105,109,49,'#166069',12);
 for(let a of [-85,-20])box(c,a,-109,9,66,gold);
 box(c,-72,-122,25,24,gold,7);box(c,-37,-152,28,46,deep);
 box(c,-45,-168,44,17,deep,3);box(c,-44,-154,42,6,gold);
 box(c,8,-97,16,49,p.accent);box(c,-221,-48,249,13,gold);
 shape(c,p.accent,[[12,-33],[57,-4],[14,-4]]);
 for(let j=0;j<3;j++)wheel(c,-170+j*72,31,x);
 let a=x/31;c.lineWidth=7;c.strokeStyle='#fed686';c.beginPath();c.moveTo(-170+14*cos(a),-31+14*sin(a));c.lineTo(-26+14*cos(a),-31+14*sin(a));c.stroke();
 let beam=grad(c.createLinearGradient(37,0,427,0),[[0,'#ffdd7b90'],[1,'#fff78600']]);shape(c,beam,[[28,-86],[437,-175],[437,7],[28,-65]]);
 halo(c,28,-76,79,'#ffbb329e');circle(c,28,-76,14,cream);
 c.restore();
 for(let i=0;i<17;i++){
  let v=(t*1.13+i/17)%1;
  c.save();c.translate(loc(t-v*1.76)-22,35+v*179+11*sin(v*9));c.globalAlpha=.86*(1-v);let r=13+46*v;
  circle(c,0,0,r,'#ebe6d4');circle(c,-r*.65,7,r*.62,'#ebe6d4');circle(c,r*.6,6,r*.57,'#ebe6d4');c.restore()
 }
}
const loc=t=>-1510+(t-2.9)*311;
function wheel(c,x,r,d){
 c.save();c.translate(x,-r);c.rotate(d/r);circle(c,0,0,r,deep);circle(c,0,0,r-5,'#bd3327');circle(c,0,0,r-10,deep);
 for(let j=0;j<4;j++){c.rotate(PI/4);box(c,-r+7,-1.8,2*r-14,3.6,'#da5941')}
 circle(c,0,0,r*.28,gold);c.restore()
}
function bridge(c){
 for(let a=-2400;a<2350;a+=236){
  c.beginPath();c.moveTo(a,-183);c.lineTo(a+237,-183);c.lineTo(a+237,-720);c.lineTo(a+209,-720);c.lineTo(a+209,-340);c.arc(a+118,-340,91,0,PI);c.lineTo(a+27,-720);c.lineTo(a,-720);c.closePath();
  c.fillStyle='#183756';c.fill();
  c.strokeStyle='#628c9c';c.lineWidth=8;c.beginPath();c.arc(a+118,-340,100,0,PI);c.stroke();
  for(let i=0;i<11;i++){c.save();c.translate(a+118,-340);c.rotate(i*PI/10);box(c,97,-3,23,6,'#7a9caa');c.restore()}
  box(c,a-22,-319,19,109,'#325374');
 }
 box(c,-2400,-216,4800,40,'#102547');box(c,-2400,-183,4800,32,'#8d4231');box(c,-2400,-156,4800,10,snow);
 for(let a=-2400;a<2400;a+=37){box(c,a,-179,20,11,'#cc7142');circle(c,a+10,-174,2.3,gold)}
}
function rise(start,t){let k=sat((t-start)/1.16);return 1+2.6*pow(k-1,3)+1.6*pow(k-1,2)}
export function create(p){
 let rng=random(p.seed),grainy=grain(p.seed,.14),cam=new PerspectiveCamera(29,16/9,1,9000),v=new Vector3();
 const stars=Array.from({length:240},()=>[rng()*1920,rng()*740,rng()*6,rng()]);
 const snowflakes=Array.from({length:275},()=>[rng()*2100,rng()*1280,rng()*6,rng()*6]);
 const forest=Array.from({length:57},(_,i)=>[-2350+i*87+rng()*40,102+135*rng(),rng()]);
 const mountains=Array.from({length:13},(_,i)=>[-3150+i*530,445+433*rng(),rng()]);
 return (c,t)=>{
  let glide=ease(2.1,13.5,t),close=ease(9.6,14.2,t),mid=sin(PI*glide);
  cam.position.set(-470+1123*glide,145+150*mid,2345-748*mid-784*close);cam.lookAt(-251+893*glide,10-37*mid+135*close,0);cam.updateMatrixWorld();
  function pt(x,y,z){v.set(x,y,z).project(cam);return [(1+v.x)*960,(1-v.y)*540]}
  function panel(x,y,z,bend,fn,flip=-1){
    if(bend<.008)return;
    let [a,b]=pt(x,y,z),[d,e]=pt(x+100,y,z),[f,g]=pt(x,y+100*sin(bend*PI/2),z-100*cos(bend*PI/2));
    c.save();c.transform((d-a)/100,(e-b)/100,(f-a)*flip/100,(g-b)*flip/100,a,b);fn();c.restore()
  }
  c.fillStyle=grad(c.createLinearGradient(0,0,0,1080),[[0,'#081536'],[.44,'#1b4971'],[.72,'#f08868'],[1,'#ffc57c']]);c.fillRect(0,0,1920,1080);
  for(let [x,y,r,b] of stars){c.globalAlpha=.66+.3*sin(3*t+b*33);if(b>.85)diamond(c,x,y,2*r,snow);else circle(c,x,y,r*.45,snow)}c.globalAlpha=1;
  let [mx,my]=pt(-52,261+98*ease(0,12,t),-920);halo(c,mx,my,295,'#f8cb692b');circle(c,mx,my,93,'#ffdb88');circle(c,mx-4,my-6,87,'#fff6ca');
  for(let i=0;i<4;i++){
   let a=pt(-1530+i*883+28*t,283+i%2*132,-1050);c.save();c.translate(...a);c.scale(.98,.41);c.globalAlpha=.32;
   for(let j=-2;j<=2;j++)circle(c,j*56,0,82-abs(j)*24,mint);box(c,-152,0,304,89,'#163d61');c.restore()
  }
  for(let [i,[x,h,b]] of mountains.entries()){
    panel(x,-354,-850+95*(i%3),rise(.22+1.68*b,t),()=>{
      let w=512;
      folded(c,['#25557b','#346e8b','#418199'][i%3],[[-w,0],[0,-h],[w,0]]);
      shape(c,'#112e5999',[[0,-h],[w,0],[-70,0],[14,-h*.45],[-45,-.64*h]]);
      let y=h*.76;
      folded(c,i%2?mint:'#e5eee0',[[-.31*w,-h*.69],[0,-h],[.27*w,-.73*h],[.12*w,-y],[.065*w,-.69*h],[-.02*w,-.8*h],[-.12*w,-.73*h],[-.17*w,-.79*h]]);
      shape(c,'#1d538c44',[[0,-h],[.27*w,-.73*h],[.12*w,-y],[.065*w,-.69*h],[-.02*w,-.8*h]])
    })
  }
  for(let k=0;k<3;k++){
    panel(0,0,-635+k*146,1,()=>{
     let pts=[[-3000,1100]];
     for(let j=-3000;j<=3000;j+=30)pts.push([j,75+63*k-100*sin(j*.0036+2*k)-53*cos(j*.0062+k)]);
     folded(c,['#669796','#276775','#174864'][k],[...pts,[3000,1100]]);
    })
  }
  for(let i=0;i<13;i++){
   let x=-1500+i*157;panel(x,-115+48*sin(i*1.5),-333,rise(1.24+i*.13,t),()=>house(c,.72+(i%4)*.13,t>2.8+i*.23,p.accent,i));
  }
  for(let [i,[x,h,b]] of forest.entries())panel(x,-224+64*b,-250,rise(1.17+b*2.25,t),()=>tree(c,h,i));
  // A folded hill and one dark cottage, waiting for the evening mail.
  panel(0,0,-190,1,()=>{
   let pts=[[180,560],[180,315],[334,231],[598,62],[818,-67],[1006,-68],[1274,5],[2200,169],[2200,700]];
   folded(c,'#0d5660',pts);shape(c,'#112f4d',[[909,-61],[2200,172],[2200,700],[1055,700]]);
   folded(c,'#cde7dc',[...pts.slice(1,-1),[1279,31],[1006,-37],[818,-41],[615,79],[355,247]]);
  });
  panel(921,49,-167,rise(2.83,t),()=>house(c,1.49,t>=12.32,p.accent,0));
  for(let [i,x] of [575,692,1122,1226,1443,1750].entries())panel(x,-53-abs(x-945)*.23+103,-124,rise(2.25+.1*i,t),()=>tree(c,164+66*(i%3),i))
  panel(0,0,-12,1,()=>bridge(c),1);
  panel(0,0,0,1,()=>train(c,t,p),1);
  for(let i=-5;i<10;i++){
   panel(i*448,-163,37,1,()=>{
    box(c,-4,-100,8,103,deep);box(c,-11,-114,22,25,gold,5);box(c,-7,-110,14,19,cream);halo(c,0,-103,56,'#ffb11a89');shape(c,deep,[[-17,-115],[0,-132],[17,-115]])
   })
  }
  for(let [i,[x,h,b]] of forest.entries())if(i%2===0)panel(x,-643-85*b,230+140*b,rise(.22+1.3*b,t),()=>tree(c,352+h*.72,i+2))
  let send=ease(9.15,12.35,t);
  if(send>0&&t<12.55){
    const flight=u=>pt(mix(loc(9.15)-328,920,u)+108*sin(TAU*u),mix(-60,120,u)+271*sin(PI*u),mix(10,-142,u));
    let [lx,ly]=flight(send);
    for(let i=0;i<24;i++){let u=send-i*.014;if(u>0){let q=flight(u);c.globalAlpha=(1-i/24)*ease(12.55,12.1,t);circle(c,...q,3.8,snow)}}c.globalAlpha=1;
    halo(c,lx,ly,94,'#ffd86f69');letter(c,lx,ly,(.76+.3*sin(PI*send))*ease(12.55,12.24,t),-.32*cos(TAU*send*2),p.accent)
  }
  if(t>13.3&&t<15.8){
    let shooting=ease(13.3,15.8,t);c.save();c.globalAlpha=sin(PI*shooting);
    let sx=182+shooting*1680,sy=322-114*shooting;
    c.translate(sx,sy);c.rotate(-.068);
    shape(c,grad(c.createLinearGradient(-375,0,0,0),[[0,'#ffe99b00'],[1,'#fef5d8']]),[[-375,0],[0,-3],[0,3]]);
    diamond(c,0,0,19,snow);halo(c,0,0,46,'#ffe8a2b4');c.restore()
  }
  if(t>12.3){
    let k=ease(12.31,13.55,t);
    let q=pt(920,190,-135);halo(c,...q,232+70*k,'#ffd65e44');
    for(let j=0;j<9;j++){let an=TAU*j/9,d=64+122*k;diamond(c,q[0]+d*cos(an),q[1]+d*sin(an),16*sin(PI*k),cream)}
  }
  for(let [a,b,r,phase] of snowflakes){
   let x=(a+2130-145*glide+t*16+24*sin(phase+t*1.41))%2100-90,y=(b+t*(21+r*12))%1280-90;
   c.globalAlpha=.4+.4*sin(phase+.7*t)**2;circle(c,x,y,r*.91,snow)
  }c.globalAlpha=1;
  let start=visible(-1,3.94,t,.91);
  if(start>0){
   c.save();c.globalAlpha=start;
   c.fillStyle=grad(c.createLinearGradient(0,0,0,925),[[0,'#0817338c'],[.34,'#112847cd'],[1,'#112c4800']]);c.fillRect(0,0,1920,925);
   c.shadowColor='#0b1c43';c.shadowOffsetY=8;c.shadowBlur=12;
   type(c,p.title,960,417-23*ease(0,3,t),181,{face:'Fraunces',color:snow,align:'center',width:1540,track:-5});
   c.shadowBlur=0;c.shadowOffsetY=0;let yy=181;
   for(let side of [-1,1]){box(c,960+side*204-125,yy,250,2,'#ffcf77');diamond(c,960+side*360,yy,14,gold)}
   letter(c,960,yy,1.04,-.12,p.accent);c.restore()
  }
  if(t>12.45){
   c.save();c.globalAlpha=ease(12.45,13.23,t);
   c.fillStyle=grad(c.createLinearGradient(0,0,0,510),[[0,'#0f244bee'],[.51,'#15365baf'],[1,'#0c254200']]);c.fillRect(0,0,1920,510);
   type(c,p.lines[0],960,164,65,{align:'center',face:'Fraunces',color:snow,width:1560});c.restore()
  }
  grainy(c,1920,1080);
 }
}
