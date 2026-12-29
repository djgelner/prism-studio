import {PI,TAU,sin,cos,mix,sat,ease,visible,random,surface,circle,grad,halo,type,grain,exp,sqrt,pow,abs} from './base.js';
function solarDisc(rng){
 const n=1560,fire=surface(n),pixels=fire.createImageData(n,n),d=pixels.data;
 const m=new Float32Array(65536).map(()=>rng());
 function noise(x,y){const i=Math.floor(x),j=Math.floor(y),u=ease(0,1,x-i),v=ease(0,1,y-j),p=(j&255)*256,q=((j+1)&255)*256,a=i&255,b=(i+1)&255;return mix(mix(m[p+a],m[p+b],u),mix(m[q+a],m[q+b],u),v)}
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
   let x=i*2/n-1,y=j*2/n-1,R=x*x+y*y;if(R>1)continue;
   let z=sqrt(1-R),q=1.8/(.95+z),u=x*q,v=y*q;
   let s=noise(4*u,4*v),h=noise(u*23+s*3,v*21+s*2);
   u+=.07*s+.021*h;v+=.12*s+.026*h;
   let a=noise(u*85,v*85),b=noise(u*200+a*2,v*200+h),p=noise(u*355,v*355);
   let spot=(1-ease(.13,.26,s))*sat((.45-h)*4),k=(s*.28+h*.27+a*.18+b*.16+p*.11-.46)*1.85+.46+.25*z-.5*spot;
   let idx=(i+j*n)*4;d[idx]=182+k*150;d[idx+1]=10+k*209;d[idx+2]=2+pow(Math.max(k,0),3)*110;d[idx+3]=255;
 }
 fire.putImageData(pixels,0,0);
 return fire.canvas;
}
function corona(rng,accent){
 let g=surface(3000);g.translate(1500,1500);g.globalCompositeOperation='lighter';
 for(let i=0;i<26000;i++){
  let a=TAU*rng(),dist=pow(rng(),2)*(.3+.7*pow(abs(cos(a-.23)),4)+.25*sin(7*a)+.13*cos(19*a))+.03;
  let r=490*(1+dist*1.32),b=.22*sin(5*a)+.1*sin(a*23)+.08*rng(),f=a+b*dist*.72;
  g.strokeStyle=i%3?'#cce5ff':accent;g.globalAlpha=(.04+.12*rng())/(1+4*dist);
  g.lineWidth=.3+rng()*2;g.beginPath();g.moveTo(488*cos(a),488*sin(a));g.quadraticCurveTo((450+r)*.5*cos(a+.13*b*dist),(450+r)*.5*sin(a+.13*b*dist),r*cos(f),r*sin(f));g.stroke()
 }
 g.globalAlpha=1;
 for(let i=0;i<330;i++){
   let a=TAU*rng(),d=1+pow(rng(),6)*63;
   g.save();g.rotate(a);g.strokeStyle=i%2?'#ff663385':'#ff441155';g.lineWidth=.8+rng()*3;
   g.beginPath();g.moveTo(485,-d*.32);g.bezierCurveTo(495+2*d,-d*.74,495+d,d*.85,485,d*.32);g.stroke();g.restore();
 }
 return g.canvas
}
export function create(p){
 const rng=random(p.seed),dust=grain(p.seed,.13),sun=solarDisc(rng),haze=corona(rng,p.accent);
 const stars=Array.from({length:1950},()=>[rng()*2300-1150,rng()*1400-700,.3+1.6*pow(rng(),6),rng()*5]);
 return (c,t)=>{
  let pull=ease(2.8,5.2,t),jump=ease(7,9.1,t),hero=ease(10.4,13.4,t);
  let x=mix(1990-25*t,1370,pull)-410*jump+285*hero,y=mix(430,540,pull);
  let r=mix(935+18*t,243,pull)+jump*118-50*hero+9*sin(.9*t);
  let dx=mix(-7.25,-1.92,ease(3.5,5.25,t));dx=mix(dx,-.032,ease(5.25,9.05,t))+.06*ease(9.1,16,t);
  let dy=-dx*.22,total=ease(8.2,9.14,t);
  c.fillStyle=grad(c.createLinearGradient(0,0,1700,1080),[[0,'#050915'],[.52,'#0b1223'],[1,'#010208']]);c.fillRect(0,0,1920,1080);
  c.globalAlpha=1-total;halo(c,x,y,r*2.9,'#db65282a');c.globalAlpha=total;halo(c,x,y,r*2.9,'#6587b344');c.globalAlpha=1;
  c.save();c.translate(960,540);c.rotate(t*.003);
  for(const [a,b,j,m] of stars){c.globalAlpha=(.4+.19*sin(t+m))*(.47+.51*total);circle(c,a*(1+.005*t),b*(1+.005*t),j,'#f3f8ff')}
  c.restore();
  c.save();c.translate(x,y);
  c.globalCompositeOperation='lighter';
  c.save();c.rotate(t*.024);
  c.globalAlpha=.47+.48*total;c.drawImage(haze,-r*1500/490,-r*1500/490,3000*r/490,3000*r/490);c.restore();
  circle(c,0,0,r*2.2,grad(c.createRadialGradient(0,0,0,0,0,r*2.2),[[0,'#ffeabc'],[.45,'#ffc072'],[.46,p.accent],[.49,'#fe772386'],[.58,'#db502034'],[1,'#86260400']]));
  c.globalCompositeOperation='source-over';c.save();c.rotate(.018*t);c.drawImage(sun,-r,-r,2*r,2*r);c.restore();
  // In the wide shot the two independent disks share almost the same angular radius.
  let mx=dx*r,my=dy*r,mr=1.041*r;
  c.globalAlpha=1;
  circle(c,mx,my,mr,grad(c.createRadialGradient(mx,my,0,mx,my,mr),[[0,'#03040b'],[.93,'#060811'],[.992,'#0c0d17'],[1,'#301d1a']]));
  c.globalAlpha=1;c.globalCompositeOperation='lighter';
  let glint=exp(-(((t-8.72)/.41)**2))+.21*exp(-(((t-9.28)/.51)**2));
  c.save();c.translate(r*.986,-r*.217);c.globalAlpha=glint;
  for(const [size,col] of [[510,'#ff652161'],[275,'#ff934788'],[116,'#ffdfb7'],[51,'#ffffff']])halo(c,0,0,size,col);
  for(let j=0;j<6;j++){c.save();c.rotate(j*TAU/12);c.scale(j===0?17:5,.11);halo(c,0,0,61,'#ffe7b9');c.restore()}
  c.restore();
  c.restore();
  // Atlas registration marks and captions.
  c.save();c.globalAlpha=1-visible(7.4,11.5,t,.65);
  type(c,'SOLAR ECLIPSE',154,126,24,{track:6,color:p.accent});
  c.strokeStyle='#f0efeab0';c.lineWidth=1.6;c.beginPath();c.moveTo(154,160);c.lineTo(391,160);c.stroke();
  c.restore();
  if(t<4){
   let a=visible(-.7,3.85,t,.65);c.save();c.globalAlpha=a;
   type(c,'400×',139,583-25*a,270,{face:'Space',track:-15});
   p.lines.slice(0,2).forEach((s,i)=>type(c,s,157,654+60*i-14*a,49,{face:'DM',weight:400,width:820}));c.restore()
  }
  if(t>=3.75&&t<8.7){
   let a=visible(3.75,8.5,t,.55);c.save();c.globalAlpha=a;
   type(c,p.lines[2],155,905-21*a,48,{width:1490});
   type(c,p.lines[3],155,966-21*a,44,{weight:400,face:'DM',width:1500,color:'#d7d9df'});c.restore();
   c.save();c.globalAlpha=visible(4.9,6.85,t,.35);
   for(let [cx,cy,label,u] of [[x+mx,y+my,'MOON',-1],[x,y,'SUN',1]]){
      c.strokeStyle='#fff9';c.lineWidth=1.7;c.beginPath();c.moveTo(cx,cy-r*.71);c.lineTo(cx,cy-r-63);c.lineTo(cx+u*58,cy-r-63);c.stroke();
      circle(c,cx,cy-r*.71,5,'#fff');type(c,label,cx+u*78,cy-r-54,25,{align:u>0?'left':'right',track:4});
   }
   c.restore()
  }
  let a=ease(11.1,12.5,t);c.save();c.globalAlpha=a;
  type(c,p.title,148,572+40*(1-a),188,{face:'Fraunces',weight:400,track:-6,width:744});
  let words=p.lines[4].split(' '),cut=Math.ceil(words.length/2);
  for(let [i,s] of [words.slice(0,cut).join(' '),words.slice(cut).join(' ')].entries())type(c,s,157,683+i*56,43,{face:'DM',weight:400,width:670});
  c.restore();dust(c,1920,1080);
  c.fillStyle='#010208';c.globalAlpha=ease(15.24,16,t);c.fillRect(0,0,1920,1080)
 }
}
