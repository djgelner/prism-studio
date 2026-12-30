"""Render a short, nonmusical mechanical hiss using Tone's offline noise source."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil,wave,array,math
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-background-networking'])
    page=b.new_page()
    page.route('**/*',lambda r:r.abort())
    page.add_script_tag(content=Path('node/node_modules/tone/build/Tone.js').read_text())
    signal=page.evaluate("""async()=>{
      const clip=await Tone.Offline(()=>{
       const n=new Tone.Noise('pink').toDestination();n.start(.05).stop(.15)
      },.25,1,44100);
      return [...clip.getChannelData(0)]
    }""")
    assert len(signal)==11025 and max(map(abs,signal[2500:6100]))>.001
    assert not any(signal[:1800]+signal[7800:])
    samples=array.array('h',[int(9600*math.exp(-i/1260)*min(1,i/70)*v) for i,v in enumerate(signal[2205:6615])])
    with wave.open('switch.wav','wb') as w:
        w.setparams((1,2,44100,0,'NONE',''));w.writeframes(samples.tobytes())
    print(len(samples),max(samples),min(samples))
    b.close()
