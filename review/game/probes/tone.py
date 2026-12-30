from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-background-networking'])
 page=b.new_page()
 page.route('**/*',lambda r:r.abort())
 page.add_script_tag(content=Path('node/node_modules/tone/build/Tone.js').read_text())
 print(page.evaluate("""async()=>{
  const clip=await Tone.Offline(()=>{
   const n=new Tone.Noise('pink').toDestination();n.start(.05).stop(.15)
  },.25,1,44100);
  const samples=clip.getChannelData(0),peak=(a,b)=>Math.max(...samples.slice(a,b).map(Math.abs));
  return {version:Tone.version,active:peak(2500,6100),before:peak(0,1800),after:peak(7800,9600),length:samples.length}
 }"""))
 b.close()
