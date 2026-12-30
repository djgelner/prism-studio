"""Play through a standalone Sunwake build with real pointer input and a controlled clock."""
import json,sys,subprocess,shutil,hashlib,time
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from studio import read_recipe

def test(game, out):
    out.mkdir(exist_ok=True,parents=True)
    errors,external,events,done=[],[],[],[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':480,'height':300},accept_downloads=True)
        def route(r):
            if r.request.url=='https://race.invalid/':
                return r.fulfill(path=game,content_type='text/html')
            external.append(r.request.url[:90])
            return r.abort()
        page.route('**/*',route)
        page.on('pageerror',lambda e:errors.append(str(e)[:120]))
        page.add_init_script("""let queue=[],now=1000;
        window.requestAnimationFrame=fn=>queue.push(fn);
        window.advance=()=>{now+=1000/6;let a=queue;queue=[];a.forEach(fn=>fn(now));
          return [document.body.dataset.screen, parseFloat(document.getElementById('mark').style.left)]}""")
        page.goto('https://race.invalid/')
        cdp=page.context.new_cdp_session(page)
        cdp.on('Tracing.dataCollected',lambda p:events.extend(p['value']))
        cdp.on('Tracing.tracingComplete',lambda _:done.append(True))
        cdp.send('Tracing.start',{'categories':'devtools.timeline,blink.user_timing','transferMode':'ReportEvents'})
        frame=lambda:page.evaluate('advance()')
        click=lambda id:page.evaluate('id=>document.getElementById(id).click()',id)
        field=lambda id:page.locator('#'+id).text_content()
        assert frame()[0]=='title',errors
        page.keyboard.press('ArrowRight')
        assert field('place')=='Coral Run'
        page.keyboard.press('ArrowLeft')
        assert field('place')=='Azure Strait'
        click('start')
        assert frame()[0]=='fly'
        page.keyboard.press('p')
        assert frame()[0]=='pause'
        page.keyboard.press('p')
        assert frame()[0]=='fly'
        page.keyboard.down('d')
        frame()
        page.keyboard.up('d')
        assert page.evaluate("parseFloat(document.getElementById('pilot').style.left)")>50
        page.keyboard.press('r')
        mode,mark=frame()
        page.mouse.move(240,150)
        page.mouse.down()
        target=None
        for n in range(150):
            if target!=mark:
                target=mark
                page.mouse.move(240+(target-50)*.165*480/21.5,150)
            mode,mark=frame()
            if mode=='end':break
        page.mouse.up()
        result=field('details')
        assert mode=='end' and field('result')=='QUALIFIED', (mode,result,errors)
        cdp.send('Tracing.end')
        deadline=time.monotonic()+15
        while not done and time.monotonic()<deadline:page.wait_for_timeout(100)
        assert done and events
        clean=[{k:e.get(k) for k in ['name','ts','ph','pid','tid']} for e in events]
        (out/'events.json').write_text(json.dumps({'traceEvents':clean}))
        with page.expect_download(timeout=7000) as download:click('save')
        saved=out/'run.json'
        download.value.save_as(saved)
        brief=read_recipe(str(saved))
        click('again')
        assert frame()[0]=='title' and field('place')=='Coral Run'
        click('prev')
        assert field('best').split()[0]==result.split('·')[1].split()[0]
        assert not errors and not external, (errors,external)
        browser.close()
    code="""import {track,replay} from './src/flight-sim.js';
    import {readFileSync} from 'node:fs';
    const b=JSON.parse(readFileSync(0,'utf8')),s=replay(track(b.stage,b.seed),b.tape).at(-1);
    console.log(s.hits+' / 10 gates · '+s.score+' pts · '+s.best+' in a row')"""
    replayed=subprocess.check_output(['node','--input-type=module','-e',code],input=json.dumps(brief),cwd=root,text=True).strip()
    assert result==replayed,(result,replayed)
    print(json.dumps(dict(htmlSha256=hashlib.sha256(game.read_bytes()).hexdigest(),pointer=result,replay=replayed,
        ticks=sum(t[0] for t in brief['tape']),recordBytes=saved.stat().st_size,traceEvents=len(clean),
        otherRequests=external,errors=errors,checks=['course selection','pause','resume','keyboard steer','restart','drag','qualify','download','advance','personal best']),indent=2))

if __name__=='__main__':
    test(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
