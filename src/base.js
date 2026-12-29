export const PI=Math.PI, TAU=2*PI, {sin,cos,exp,sqrt,pow,abs}=Math;
export const mix=(a,b,f)=>a+(b-a)*f, sat=x=>Math.min(Math.max(x,0),1);
export function ease(a,b,t){let u=sat((t-a)/(b-a));return u*u*(3-2*u)}
export const visible=(a,b,t,r=.45)=>ease(a,a+r,t)*ease(b,b-r,t);
export function random(s){return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}}
export function surface(w,h=w){const cv=document.createElement('canvas');cv.width=w;cv.height=h;return cv.getContext('2d')}
export function circle(c,x,y,r,col){c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=col;c.fill()}
export function grad(g,stops){for(const [p,c] of stops)g.addColorStop(p,c);return g}
export function halo(c,x,y,r,color){circle(c,x,y,r,grad(c.createRadialGradient(x,y,0,x,y,r),[[0,color],[1,color.slice(0,7)+'00']]))}
export function type(c,txt,x,y,size,opt={}){
 const {color='#fff',face='Space',weight=700,align='left',track=0,width=1700}=opt;
 c.save();c.textAlign=align;c.fillStyle=color;c.font=weight+' '+size+'px '+face;c.letterSpacing=track+'px';c.fillText(txt,x,y,width);c.restore();
}
export function grain(seed,opacity=.05){
 const r=random(seed),g=surface(384),d=g.createImageData(384,384);
 for(let i=0;i<d.data.length;i+=4){let f=r()*255;d.data.set([f,f,f,255],i)}g.putImageData(d,0,0);
 return (c,w,h)=>{c.save();c.globalCompositeOperation='overlay';c.globalAlpha=opacity;c.fillStyle=c.createPattern(g.canvas,'repeat');c.fillRect(0,0,w,h);c.restore()}
}
