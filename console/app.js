'use strict';
const $=id=>document.getElementById(id);
const from64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const url=(content,type)=>URL.createObjectURL(new Blob([content],{type}));
const scripts={};
function moduleURL(name,replace={}){
 let s=data.sources[name];for(const [a,b] of Object.entries(replace))s=s.replaceAll(a,b);
 return url(s,'text/javascript')
}
let fontPromise;
async function engine(id){
 if(!fontPromise)fontPromise=Promise.all(Object.entries(data.fonts).map(async ([name,src])=>{
  const [face,weight]=name.split('.');const f=new FontFace(face,'url('+src+')',{weight});document.fonts.add(await f.load())
 }));
 await fontPromise;
 scripts.base??=moduleURL('base');
 if(id==='bloom')scripts.rose??=moduleURL('bloom-data');
 if(id==='zest'||id==='nightpost')scripts.core??=moduleURL('three.core');
 if(id==='zest')scripts.three??=moduleURL('three.module',{'./three.core.js':scripts.core});
 scripts[id]??=moduleURL(id,{'./base.js':scripts.base,'./bloom-data.js':scripts.rose,'../node_modules/three/build/three.core.js':scripts.core,'../node_modules/three/build/three.module.js':scripts.three});
 return (await import(scripts[id])).create
}
const names={bloom:'In Bloom',umbra:'Totality',nightpost:'The Night Post',zest:'Zest'};
const notes={
 bloom:['Kinetic botany','Watch a single five-petal curve unfurl into 140 luminous filaments. ManimGL supplied the curve, Remotion timed the titles and Voicebox leveled the original score.','Closing title','Opening line','Last line'],
 umbra:['Science explainer','A change in scale turns two facts into an eclipse. Procedural solar texture, a moving lunar silhouette and a hand-timed diamond ring carry the explanation.','Closing title','First line','Second line','Distance','Apparent size','Closing sentence'],
 nightpost:['Paper animation','A tiny mail train crosses a folding mountain village. Follow the envelope from the carriage to the one house whose lights are still off.','Opening title','Ending line'],
 zest:['Vertical spot','A fictional citrus drink in five shots. A turned aluminum profile, a wraparound label, condensation and fresh-cut orange wheels share one Three.js scene.','Can name','Flavor','Backdrop 1','Backdrop 2','Top line','Bottom line']
};
const movies={},drafts={},buttons={};
let id,job,request=0,debounce,filter='all',busy=false,download;
for(let [key,item] of Object.entries(data.films)){
 const el=document.createElement('button');el.className='choice';el.onclick=()=>select(key);
 el.innerHTML='<img alt=""><span><b></b><span></span></span>';el.querySelector('img').src=item.poster;el.querySelector('b').textContent=names[key];
 el.querySelector('span span').textContent=notes[key][0]+' · '+item.sec+'s';
 $('choices').append(el);buttons[key]=el;drafts[key]=structuredClone(item.brief)
}
function select(key){
 id=key;document.querySelector('.player').classList.toggle('tall',key==='zest');const item=data.films[key];$('info').replaceChildren();
 for(let k in buttons)buttons[k].classList.toggle('active',k===key);
 movies[key]??=url(from64(item.video),'video/mp4');
 $('video').src=movies[key];$('video').poster=item.poster;$('play').hidden=false;
 $('print').href=$('swatch').src=item.card;$('print').download=key+'-print.png';
 const cuts=$('cuts');cuts.replaceChildren();
 add(cuts,'span',item.cuts.length>1?'Rea · suggested cuts':'Rea · one continuous shot','mono');
 for(const time of item.cuts.slice(1)){
  const jump=add(cuts,'button',time.toFixed(2)+'s','small');
  jump.title='Play from suggested transition';
  jump.onclick=()=>{$('video').currentTime=time;$('play').click()}
 }
 $('save').href=movies[key];$('save').download=key+'.mp4';
 $('heading').textContent='Screening room';$('name').textContent=names[key];$('description').textContent=notes[key][1];
 $('meta').textContent=(key==='zest'?'9:16':'16:9')+'  /  '+item.sec+' SEC  /  24 FPS  /  720p';
}
$('play').onclick=()=>$('video').play().catch(()=>{$('info').textContent='Use Save MP4 to play this video in your media player.'});
$('video').onplay=()=>{$('play').hidden=true};
$('video').onended=()=>{$('play').hidden=false};
function showEdit(enabled){
 $('video').pause();$('video').hidden=enabled;$('play').hidden=enabled||$('video').currentTime>0;
 $('toolshelf').hidden=enabled;$('watchbuttons').hidden=enabled;$('library').hidden=enabled;
 for(let k of ['bar','live','edit'])$(k).hidden=!enabled;
 if(!enabled){$('description').textContent=notes[id][1];request++;clearTimeout(debounce);job?.dispose?.();job=null;$('live').replaceChildren();$('heading').textContent='Screening room';$('info').replaceChildren();return}
 $('description').textContent=id==='bloom'?'Change the rose shape to redraw the curve and its equation. The three layers use the same petal count.':notes[id][1];
 $('heading').textContent='Remix film';$('time').max=data.films[id].sec*24-1;$('time').value={bloom:334,zest:228,umbra:324,nightpost:34}[id];loadForm();
}
function loadForm(){
 let d=drafts[id];
 $('title').setCustomValidity('');$('titleWrap').firstChild.nodeValue=notes[id][2];$('title').value=d.title;$('title').maxLength=id==='zest'?8:26;
 $('copy').replaceChildren();
 d.lines.forEach((s,i)=>{
  let el=document.createElement('label');el.textContent=notes[id][3+i];let input=document.createElement('input');
  input.required=true;input.value=s;input.maxLength=id==='zest'?[18,6,6,12,12][i]:56;
  input.onfocus=()=>{if(busy)return;$('time').value=({bloom:[47,332],umbra:[30,30,132,132,331],nightpost:[340],zest:[221,134,134,230,238]})[id][i];paint()};
  el.append(input);$('copy').append(el);
 });
 $('petalField').hidden=id!=='bloom';$('petals').value=String(d.petals||5);
 $('accent').value=d.accent;$('seed').value=d.seed;
 update()
}
function paint(){
 let n=+$('time').value;$('timer').textContent=(n/24).toFixed(2)+' / '+data.films[id].sec+' s';
 if(job)job.paint(n/24)
}
async function update(){
 clearTimeout(debounce);
 if(!$('edit').checkValidity()||busy)return;
 let gen=++request;
 drafts[id]={scene:id,...(id==='bloom'?{petals:Number($('petals').value)}:{}),title:$('title').value,lines:[...$('copy').querySelectorAll('input')].map(i=>i.value),accent:$('accent').value,seed:Number($('seed').value)};
 try{
  $('info').textContent='Drawing preview…';
  const make=await engine(id);
  if(gen!==request)return;
  job?.dispose?.();job=null;
  const draw=make(drafts[id],2/3);
  const canvas=document.createElement('canvas');canvas.width=id==='zest'?720:1280;canvas.height=id==='zest'?1280:720;
  const ctx=canvas.getContext('2d');ctx.scale(2/3,2/3);
  job={canvas,dispose:draw.dispose,paint(t){ctx.save();draw(ctx,t);ctx.restore();return canvas}};
  $('live').replaceChildren(canvas);paint();$('info').textContent='';
 }catch(e){job=null;$('info').textContent='Preview unavailable. Save your brief for the desktop renderer. '+e.message}
}
$('time').oninput=()=>{paint()};
$('title').onfocus=()=>{if(!busy){$('time').value={bloom:334,zest:229,umbra:324,nightpost:26}[id];paint()}};
$('settings').oninput=ev=>{
 if(ev.target.id==='petals')$('time').value=245;
 if(ev.target.type==='text')ev.target.setCustomValidity(ev.target.value.trim()?'':'Enter visible text');
 clearTimeout(debounce);debounce=setTimeout(update,240)
};
$('back').onclick=()=>{if(!busy)showEdit(false)};
$('reset').onclick=()=>{drafts[id]=structuredClone(data.films[id].brief);$('title').setCustomValidity('');loadForm()};
$('remix').onclick=()=>showEdit(true);
function link(blob,filename,txt){let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=filename;a.textContent=txt;return a}
$('brief').onclick=async()=>{if(!$('edit').reportValidity())return;await update();link(new Blob([JSON.stringify(drafts[id],null,2)],{type:'application/json'}),id+'-edit.json','Save').click()};
$('edit').onsubmit=async e=>{
 e.preventDefault();if(busy)return;await update();if(!job||busy)return;
 busy=true;for(let k of ['settings','back','time','reviewTab'])$(k).disabled=true;
 try{
  const secs=data.films[id].sec;
  const out=await encode(job,secs,from64(data.films[id].aac),i=>{$('time').value=i;$('timer').textContent=(i/24).toFixed(2)+' / '+secs+' s';$('info').textContent='Rendering '+Math.floor(100*i/(secs*24))+'% · Keep this tab open.'});
  if(download)URL.revokeObjectURL(download.href);
  download=link(out,id+'-edit.mp4','Download your new MP4 ↓');
  $('info').replaceChildren(download);$('time').value={bloom:334,zest:228,umbra:324,nightpost:247}[id];paint()
 }catch(e){$('info').textContent=e.message}
 finally{busy=false;for(let k of ['settings','back','time','reviewTab'])$(k).disabled=false}
};
function tab(r){
 $('video').pause();$('films').hidden=r;$('review').hidden=!r;
 $('reviewTab').classList.toggle('on',r);$('filmsTab').classList.toggle('on',!r)
}
$('reviewTab').onclick=()=>tab(true);$('filmsTab').onclick=()=>tab(false);
const labels={all:'All',candidate:'In use',reference:'Reference',worker:'Isolated',hold:'Hold'};
function add(parent,tag,text,cls=''){let el=document.createElement(tag);el.className=cls;el.textContent=text;parent.append(el);return el}
function review(){
 $('filters').replaceChildren();$('tools').replaceChildren();
 for(const [k,v] of Object.entries(labels)){
  const recs=data.review.filter(a=>k==='all'||a.decision===k);
  const btn=add($('filters'),'button',v+' · '+recs.length,k===filter?'on':'');btn.onclick=()=>{filter=k;review()}
 }
 const score=a=>a.impact*a.certainty;
 const list=data.review.filter(a=>filter==='all'||a.decision===filter).sort((a,b)=>($('sort').value==='id'?0:score(b)-score(a))||a.id-b.id);
 for(let ent of list){
  let el=add($('tools'),'details',''),sum=add(el,'summary','');
  add(sum,'span',String(ent.id).padStart(2,'0'),'no');add(sum,'b',ent.name);
  add(sum,'span',labels[ent.decision],'status '+ent.decision);
  add(sum,'span',ent.impact+' × '+ent.certainty+' = '+score(ent),'mono score');
  let body=add(el,'div','','entry');add(body,'b',ent.kind);
  for(let s of [ent.why,ent.use,ent.license,'Impact '+ent.impact+' × certainty '+ent.certainty+' = '+score(ent)+'. '+ent.evidence])add(body,'p',s);
  add(body,'div','Reviewed revision • '+ent.revision.slice(0,12),'no');
  ent.sources.forEach((u,i)=>{let link=add(body,'a',(i+1)+'  '+u.split('/').pop().split('#')[0]+' ↗');link.href=u;link.target='_blank';link.rel='noopener noreferrer'})
 }
}
$('sort').onchange=review;$('notice').onclick=()=>{$('credits').textContent=data.licenses;$('licenses').showModal()};
review();select('bloom');
$('import').onclick=()=>$('upload').click();
$('upload').onchange=async()=>{
 const file=$('upload').files[0];$('upload').value='';
 if(!file)return;
 try{
  if(file.size>8192)throw Error('The brief exceeds 8 KiB.');
  const d=JSON.parse(await file.text());
  if(!d||Object.keys(d).sort().join()!==(d.scene==='bloom'?'accent,lines,petals,scene,seed,title':'accent,lines,scene,seed,title')||typeof d.scene!=='string'||!Object.hasOwn(names,d.scene))throw Error('Choose a Prism JSON brief.');
  let limits=d.scene==='zest'?[8,18,6,6,12,12]:d.scene==='bloom'?[26,56,56]:d.scene==='nightpost'?[26,56]:[26,56,56,56,56,56];
  if((d.scene==='bloom'&&![3,5,7,9].includes(d.petals))||!Number.isInteger(d.seed)||d.seed<0||d.seed>999999||typeof d.accent!=='string'||!/^#[0-9a-fA-F]{6}$/.test(d.accent)||!Array.isArray(d.lines)||d.lines.length!==limits.length-1||
    ![d.title,...d.lines].every((s,i)=>typeof s==='string'&&s.trim()&&s.length<=limits[i]&&!/[\p{C}\p{Zl}\p{Zp}]/u.test(s)))throw Error('Check the field lengths, color and seed in the brief.');
  drafts[d.scene]=d;select(d.scene);showEdit(true)
 }catch(e){$('info').textContent='Could not open brief. '+(e instanceof SyntaxError?'Check the JSON syntax.':e.message)}
};
