import {surface} from './base.js';
const faces={Space:'space-grotesk',Fraunces:'fraunces',Anton:'anton',DM:'dm-sans'};
export async function start(proj,shortSide=720){
 const {scene}=proj;
 await Promise.all(Object.entries(faces).flatMap(([face,file])=>(face==='Anton'?[400]:[400,700]).map(async weight=>{
 const font=await new FontFace(face,'url(./media/fonts/'+file+'-'+weight+'.woff2)',{weight:String(weight)}).load();document.fonts.add(font)
 })));
 const [w,h]=scene==='zest'?[1080,1920]:[1920,1080],s=shortSide/1080;
 const c=surface(Math.round(w*s),Math.round(h*s));c.scale(s,s);
 const draw=await (await import('./'+scene+'.js')).create(proj,s);
 return {canvas:c.canvas,paint(t){c.save();c.clearRect(0,0,w,h);draw(c,t);c.restore();return c.canvas}}
}
