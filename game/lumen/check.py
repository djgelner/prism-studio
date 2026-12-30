"""Exercise both solutions and one dead end on a controlled animation clock."""
import shutil,sys,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
game=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2])
dest.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
    page=b.new_page(viewport={'width':1100,'height':670})
    errors,other=[],[]
    page.on('pageerror',lambda e:errors.append(str(e)[:160]))
    def route(r):
        if r.request.url=='https://lumen.invalid/':return r.fulfill(path=game,content_type='text/html')
        other.append(r.request.url[:70])
        return r.abort()
    page.route('**/*',route)
    page.add_init_script("""let queue=[],t=1;window.requestAnimationFrame=f=>queue.push(f);window.advance=(ms=0)=>{t+=ms;let a=queue;queue=[];a.forEach(f=>f(t));return document.body.dataset.phase}""")
    page.goto('https://lumen.invalid/')
    frame=lambda ms=0:page.evaluate('t=>advance(t)',ms)
    assert frame(200)=='select',errors
    page.wait_for_function('document.fonts.status==="loaded"',polling=100)
    page.wait_for_timeout(400)
    page.screenshot(path=dest/'lumen.jpg',quality=93)
    page.set_viewport_size({'width':390,'height':844})
    page.wait_for_timeout(200)
    frame()
    page.wait_for_timeout(400)
    page.screenshot(path=dest/'lumen-small.jpg',quality=92)
    page.set_viewport_size({'width':640,'height':400})
    page.wait_for_timeout(200)
    frame()
    def play(route):
        for n in route:
            box=page.locator('button[data-n="'+n+'"]').bounding_box()
            page.mouse.click(box['x']+box['width']/2,box['y']+box['height']/2)
            assert frame()=='moving',errors
            frame(310)
            status=frame(3100)
            frame(140)
        return status,int(page.locator('#power').text_content())
    results={}
    for order,want in [('36','loss'),('123456','win'),('612345','win')]:
        page.evaluate("document.getElementById('reset').click()")
        result=play(order)
        print(order,result,file=sys.stderr)
        assert result[0]==want and (order!='612345' or result[1]==4),result
        results[order]=result
    assert not errors and not other
    print(json.dumps(dict(sha256=hashlib.sha256(game.read_bytes()).hexdigest(),routes=results,errors=errors,requests=other),indent=2))
    b.close()
