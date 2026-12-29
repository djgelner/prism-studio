// Small ISO BMFF writer for this studio only. Each track is one contiguous chunk.
// AVC baseline at 24 fps (no B frames), AAC-LC stereo at 48 kHz from the master.
const bytes=(...v)=>new Uint8Array(v),u16=v=>bytes(v>>8,v),u32=v=>bytes(v>>>24,v>>>16,v>>>8,v);
const zeros=n=>new Uint8Array(n),ascii=s=>new TextEncoder().encode(s);
function join(...a){let v=zeros(a.reduce((s,b)=>s+b.length,0)),o=0;for(const b of a){v.set(b,o);o+=b.length}return v}
function box(k,...parts){let v=join(...parts);return join(u32(v.length+8),ascii(k),v)}
const full=(k,flags,...parts)=>box(k,u32(flags),...parts);
const matrix=join(...[65536,0,0,0,65536,0,0,0,1073741824].map(u32));
function mux(width,height,secs,frames,config,sync,aac){
 const ftyp=box('ftyp',ascii('isom'),u32(512),ascii('isomiso2avc1mp41'));
 let audio=[];
 for(let i=0;i<aac.length;){
   const len=(aac[i+3]&3)*2048+aac[i+4]*8+(aac[i+5]>>5);
   if(aac[i]!==255||len<8||i+len>aac.length)throw Error('Invalid soundtrack');
   audio.push(aac.subarray(i+7,i+len));i+=len
 }
 audio.shift(); // First encoded AAC packet is priming.
 if(audio.length!==Math.ceil(secs*48000/1024)||frames.length!==24*secs)throw Error('Frame or sample count mismatch');
 const videoBytes=frames.reduce((n,b)=>n+b.length,0),offset=ftyp.length+8;
 function track(video){
  const id=video?1:2,clock=video?24000:48000,samples=video?frames:audio;
  const tk=full('tkhd',7,zeros(8),u32(id),u32(0),u32(secs*1000),zeros(12),u16(video?0:256),u16(0),matrix,u32(video?width*65536:0),u32(video?height*65536:0));
  const md=full('mdhd',0,zeros(8),u32(clock),u32(clock*secs),u16(0x55c4),u16(0));
  const hd=full('hdlr',0,u32(0),ascii(video?'vide':'soun'),zeros(12),ascii('Prism'),bytes(0));
  const ref=box('dinf',full('dref',0,u32(1),full('url ',1)));
  const entry=join(zeros(6),u16(1));
  const sample=video?box('avc1',entry,zeros(16),u16(width),u16(height),u32(72*65536),u32(72*65536),zeros(4),u16(1),zeros(32),u16(24),u16(65535),box('avcC',config)):
   box('mp4a',entry,zeros(8),u16(2),u16(16),u32(0),u32(48000*65536),full('esds',0,bytes(3,25,0,2,0,4,17,64,21,0,8,0),u32(256000),u32(192000),bytes(5,2,0x11,0x90,6,1,2)));
  // Keep the exact final duration when the cut ends partway through an AAC packet.
  const tail=secs*48000%1024;
  const timing=(!video&&tail)?full('stts',0,u32(2),u32(samples.length-1),u32(1024),u32(1),u32(tail)):full('stts',0,u32(1),u32(samples.length),u32(video?1000:1024));
  const table=box('stbl',full('stsd',0,u32(1),sample),timing,
   full('stsc',0,u32(1),u32(1),u32(samples.length),u32(1)),full('stsz',0,u32(0),u32(samples.length),...samples.map(a=>u32(a.length))),
   full('stco',0,u32(1),u32(offset+(video?0:videoBytes))),video?full('stss',0,u32(sync.length),...sync.map(u32)):zeros(0));
  return box('trak',tk,box('mdia',md,hd,box('minf',video?full('vmhd',1,zeros(8)):full('smhd',0,zeros(4)),ref,table)))
 }
 const movie=box('moov',full('mvhd',0,zeros(8),u32(1000),u32(secs*1000),u32(65536),u16(256),zeros(10),matrix,zeros(24),u32(3)),track(true),track(false));
 return new Blob([ftyp,u32(8+videoBytes+audio.reduce((n,b)=>n+b.length,0)),ascii('mdat'),...frames,...audio,movie],{type:'video/mp4'})
}
async function encode(job,seconds,aac,progress){
 const {width,height}=job.canvas,opts={codec:'avc1.42001f',width,height,bitrate:6200000,framerate:24,latencyMode:'realtime',avc:{format:'avc'}};
 if(!globalThis.VideoEncoder||!(await VideoEncoder.isConfigSupported(opts)).supported)throw Error('H.264 export needs a current Chrome or Edge browser. Save the brief for the Python renderer.');
 let config,error,frames=[],sync=[];
 let enc=new VideoEncoder({output:(chunk,meta)=>{
   if(meta.decoderConfig?.description)config=new Uint8Array(meta.decoderConfig.description);
   if(chunk.timestamp!==Math.round(frames.length*1e6/24))error=Error('Encoder skipped a frame. Save the brief for desktop rendering.');
   let dst=zeros(chunk.byteLength);chunk.copyTo(dst);frames.push(dst);
   if(chunk.type==='key')sync.push(frames.length)
 },error:e=>error=e});
 try{
  enc.configure(opts);
  for(let i=0;i<seconds*24;i++){
    if(error)throw error;
    let v=new VideoFrame(job.paint(i/24),{timestamp:Math.round(i*1e6/24)});
    enc.encode(v,{keyFrame:i%48===0});v.close();
    if(i%4===0||enc.encodeQueueSize>4){progress(i);await new Promise(r=>setTimeout(r,5))}
    while(enc.encodeQueueSize>5&&!error)await new Promise(r=>setTimeout(r,6))
  }
  await enc.flush();if(error)throw error;
  if(!config)throw Error('Encoder did not supply AVC parameters.');
  return mux(width,height,seconds,frames,config,sync,aac)
 }finally{if(enc.state!=='closed')enc.close()}
}
