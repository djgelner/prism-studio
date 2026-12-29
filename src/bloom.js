// Prism | In Bloom. The rose and the easing track come from the isolated toolchain.
import {bloomData} from './bloom-data.js'
import {PI,TAU,sin,cos,pow,sqrt,sat,mix,exp,abs,ease,visible,random,surface,circle,grad,halo,type,grain} from './base.js'
const paper='#ffefdd',gold='#ffbb61',ice='#68dfed'
const samplePoints=n=>(bloomData.variants[n]||bloomData.points).map(([x,y],i)=>[x,y,Math.hypot(x,y),i/(bloomData.points.length-1)])
const tint=(a,b,t)=>'#'+[1,3,5].map(i=>Math.round(mix(parseInt(a.slice(i,i+2),16),parseInt(b.slice(i,i+2),16),sat(t))).toString(16).padStart(2,'0')).join('')
function flare(c,x,y,r,col){
 c.save();c.translate(x,y);halo(c,0,0,4*r,col+'55');halo(c,0,0,1.8*r,col+'ba');
 c.save();c.scale(3,.08);halo(c,0,0,r*2,col);c.restore();
 circle(c,0,0,r*.25,paper);c.restore()
}
export function create(p,s){
 const points=samplePoints(p.petals)
 const rng=random(p.seed),noise=grain(p.seed,.052)
 const sparks=Array.from({length:1300},()=>[rng()*TAU,rng(),rng()*2-1,rng()*9,rng()])
 const fog=surface(480,270),sun=p.accent
 const spec=[sun,ice,gold,'#ff77bf',paper]
 const layer=surface(1920*s,1080*s)
 const planes=[{lines:62,top:sun,tip:'#ffdf96'},{lines:42,top:'#3b6fd5',tip:ice},{lines:36,top:'#d83894',tip:'#ffb97a'}]
 const ink=planes.map(o=>Array.from({length:o.lines},(_,i)=>tint(o.top,o.tip,i/o.lines)))
 return (out,t)=>{
  // Eased dolly toward the sheet of lines, then orbit to see the depth.
  const sweep=ease(3.3,7.72,t),spread=ease(3.72,8.16,t),burst=ease(7.28,8.25,t),end=ease(11.3,13.07,t)
  const pulse=exp(-16*(t-8.06)**2),travel=sin(sweep*PI)
  const radius=395+390*travel+46*burst-96*end+11*sin(t*2)*spread+17*pulse
  const ox=1290-330*ease(3.25,5.8,t)+370*end,oy=540+46*travel
  const roll=PI*.5+.08*t+sweep*2.5+.21*spread*t+.14*sin(t)
  const tilt=.01+travel*1.19+spread*(.42*cos((t-7.6)*1.06)+.19)
  const ct=cos(tilt),st=sin(tilt)
  function project(x,y,z){
    let Y=y*ct-z*st,Z=z*ct+y*st,m=1770/(1770-Z)
    return [ox+x*m,oy+Y*m,m]
  }
  const intro=1-ease(3.1,4,t)
  out.fillStyle=grad(out.createLinearGradient(0,0,1700,1000),[[0,'#020d1d'],[.36,'#081325'],[.77,'#080817'],[1,'#150e21']])
  out.fillRect(0,0,1920,1080)
  halo(out,ox,oy,960,sun+'17');halo(out,ox+330,oy+244,690,'#2462a724')
  // Screen-printed drafting grid behind the original polar plot.
  out.save();out.translate(ox,oy);out.globalAlpha=.56*intro+.16*end
  out.strokeStyle='#80c6d648';out.lineWidth=1.35
  for(let j=1;j<=4;j++){out.beginPath();out.arc(0,0,radius*j/4,0,TAU);out.stroke()}
  for(let j=0;j<120;j++){
    out.rotate(TAU/120);out.beginPath();out.moveTo(j%10===0?0:radius-1,0);out.lineTo(radius+(j%5?6:18),0);out.stroke()
  }
  out.restore()
  let c=layer;c.save();c.setTransform(s,0,0,s,0,0);c.clearRect(0,0,1920,1080);c.globalCompositeOperation='lighter'
  for(let [a,u,d,f,q] of sparks){
    let angle=a+t*(.034+.06*u),r=(.6+u*2.8)*radius,w=project(r*cos(angle),r*sin(angle),330*d)
    c.globalAlpha=(.28+.72*spread)*(.19+.24*sin(t+f)**2)
    circle(c,w[0],w[1],Math.max(.25,q*q*2.62*w[2]),spec[Math.floor(f)%5])
  }
  const visiblePart=Math.min(1,.04+.96*ease(-.35,3.85,t))
  for(let [h,{lines}] of planes.entries()){
    const growth=h===0?1:ease(4.2+.7*h,6.78+.7*h,t)
    if(!growth)continue
    const twist=h===0?0:h===1?.62:-.23
    const hue=ink[h],mult=[1,.81,.59][h]
    for(let i=0;i<lines;i++){
      let v=i/(lines-1),reveal=i===0?1:ease(3.2+v*1.92,4.65+v*2.3,t)
      if(!reveal)continue
      let theta=roll+twist+spread*(v*.52+.12*sin(t*.8+v*PI+h)+.09*cos(v*4*PI+t*.9+h))
      let C=cos(theta),S=sin(theta)
      let r=radius*mult*growth*(1-.26*v*spread)
      let height=radius*spread*mult
      const sample=h===0&&i===0?2:9
      let cap=Math.floor((points.length-1)*visiblePart),shine=(t*.21+v*.19+h*.4)%1
      let pos
      c.beginPath()
      for(let j=0;j<=cap;j+=sample){
        const [px,py,u,k]=points[j]
        let elev=height*(.26*sin(PI*2*u+v*4.35+.88*t+.86*h)+.43*(v-.5)+.19*sin(t*1.3+k*(2*p.petals)*PI))*(1-u*.33)
        let [x,y]=project((C*px-S*py)*r,(S*px+C*py)*r,elev)
        c.lineTo(x,y)
        if((k>=shine&&k<shine+.003)||j+sample>cap&&intro>.1)pos=[x,y]
      }
      let rim=i===0||i===lines-1
      c.strokeStyle=hue[i];c.lineWidth=rim?2.7:1.45
      c.globalAlpha=reveal*growth*(rim?.83:.24+.14*sin(v*19+.92*t)**2)*(1-.37*h/2);c.stroke()
      if(h===0&&i===0&&pos&&intro>.05){
        c.globalAlpha=intro;flare(c,...pos,27,gold)
      }else if(pos&&i%3===1){
        c.globalAlpha=reveal*.84*growth;circle(c,...pos,1.9,hue[i])
      }
    }
  }
  if(spread>0){c.save();c.globalCompositeOperation='source-over';c.globalAlpha=.86*spread*(1-pulse);halo(c,ox,oy,radius*.45,'#6d222c');c.restore()}
  // Pollen follows a golden-angle spiral on a convex disk.
  const pollen=ease(6.4,8.43,t)
  if(pollen>0){
    for(let i=0;i<810;i++){
      let f=i/810,a=i*PI*(3-sqrt(5))+roll+.1*t,r=sqrt(f)*radius*.22*pollen
      let [x,y,m]=project(r*cos(a),r*sin(a),radius*(.45-.19*f+.03*sin(i*.41+t*2))*pollen)
      c.globalAlpha=pollen*(.55+.41*sin(t*3+i*.332)**2);circle(c,x,y,1.4*m*(1+f),i%4?gold:paper)
    }
  }
  c.restore()
  out.save();out.globalCompositeOperation='lighter'
  fog.clearRect(0,0,480,270);fog.drawImage(c.canvas,0,0,480,270)
  out.save();out.filter='blur('+Math.max(1,s*24)+'px)';out.globalAlpha=.48;out.drawImage(fog.canvas,0,0,1920,1080);out.restore()
  out.drawImage(c.canvas,0,0,1920,1080);
  if(pulse>0){out.globalAlpha=.84*pulse;flare(out,ox,oy-19,116,'#ffe7c8')}
  out.restore()
  // The entrance and exit motion below are sampled at exactly 24 fps.
  if(t<4.0||t>=11.94){
    const last=t>=11.94
    const frame=Math.min(last?70:95,Math.max(0,Math.floor((last?t-11.94:t)*24)))
    const [x,y,scale,rot,opacity]=bloomData.motion[frame]
    out.save();out.globalAlpha=opacity;out.translate(169+x,558+y);out.rotate(rot);out.scale(scale,scale)
    type(out,last?'KINETIC BOTANY':'A POLAR ROSE',3,-199,27,{color:sun,track:7,width:596})
    type(out,last?p.title:p.lines[0],-9,0,last?156:162,{weight:400,face:'Fraunces',track:-6,color:paper,width:682})
    type(out,last?p.lines[1]:'r = cos('+p.petals+'θ)',2,110,last?43:54,{weight:400,face:'DM',color:'#ace4eb',width:646})
    out.restore()
  }
  noise(out,1920,1080)
  out.globalAlpha=ease(15.42,16,t);out.fillStyle='#020617';out.fillRect(0,0,1920,1080)
 }
}
