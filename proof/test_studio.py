"""Check the packed studio and export a real, edited film using a local Chromium."""
from pathlib import Path
import hashlib, json, os, shutil, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
dest=Path(sys.argv[1]).resolve()
dest.mkdir(parents=True,exist_ok=False)
os.chdir(ROOT)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
issues=[]
seen={}
def route(req):
    if req.request.url=='https://studio.invalid/':return req.fulfill(path='Prism.html',content_type='text/html')
    issues.append(req.request.url[:90])
    return req.abort()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-background-networking'])
    page=browser.new_page(viewport={'width':1350,'height':880},accept_downloads=True,service_workers='block')
    page.on('pageerror',lambda error:issues.append(str(error)[:300]))
    page.route('**/*',route)
    page.goto('https://studio.invalid/',timeout=60000)
    page.set_default_timeout(9500)
    page.wait_for_selector('.choice')
    page.screenshot(path=dest/'screen.jpg',full_page=True)
    for n,(key,title) in enumerate([('bloom','Wild light'),('umbra','Shadow'),('nightpost','Sky mail'),('zest','POP')]):
        page.locator('.choice').nth(n).click()
        page.click('#play')
        page.wait_for_timeout(950)
        watch=page.locator('video')
        elapsed=watch.evaluate('v=>v.currentTime')
        assert elapsed>.1
        for link,file,src in [('print',key+'.png','console/cards/'+key+'/print.png'),('save',key+'.mp4','console/'+key+'.mp4')]:
            with page.expect_download() as d:page.locator('#'+link).click()
            d.value.save_as(dest/file)
            assert sha(dest/file)==sha(src)
        jumps=page.locator('#cuts button')
        shots=json.loads(Path('console/cards',key,'cuts.json').read_text())['shots']
        assert len(shots)-1==jumps.count()
        if jumps.count():
            jumps.last.click()
            page.wait_for_timeout(250)
            assert shots[-1]['start']-.06<=watch.evaluate('v=>v.currentTime')<shots[-1]['start']+1.2
        page.click('#remix')
        page.wait_for_selector('canvas')
        page.locator('#title').fill(title)
        page.wait_for_timeout(740)
        if key=='bloom':
            page.locator('#petals').select_option('9')
            page.wait_for_timeout(800)
            assert page.locator('#time').input_value()=='245'
            page.screenshot(path=dest/'edit.jpg')
        with page.expect_download() as d:page.click('#brief')
        d.value.save_as(dest/(key+'.json'))
        assert json.loads((dest/(key+'.json')).read_text())['title']==title
        seen[key]=dict(playback_seconds=round(elapsed,3),jumps=jumps.count(),print_and_movie_hashes='PASS',edited_brief='PASS')
        if key=='bloom':
            page.click('button[type=submit]')
            page.wait_for_timeout(1800)
            page.locator('#settings:enabled').wait_for(state='attached',timeout=180000)
            assert page.locator('#info a').count(),page.locator('#info').inner_text()
            with page.expect_download() as d:page.locator('#info a').click()
            changed=dest/'bloom-edit.mp4'
            d.value.save_as(changed)
            seen['edited_export']=json.loads(subprocess.check_output([sys.executable,'project.py','check',str(changed)]))
        page.click('#back')
    page.set_input_files('#upload',dest/'bloom.json')
    page.wait_for_selector('canvas')
    assert page.locator('#title').input_value()=='Wild light' and page.locator('#petals').input_value()=='9'
    page.click('#reset')
    assert page.locator('#petals').input_value()=='5'
    page.click('#back')
    page.set_input_files('#upload','package.json')
    page.wait_for_timeout(400)
    assert 'Could not open brief' in page.locator('#info').text_content()
    page.click('#reviewTab')
    assert page.locator('details').count()==20
    page.click('#filters button:nth-child(4)')
    assert page.locator('details').count()==6
    page.locator('summary').first.click()
    page.screenshot(path=dest/'tools.jpg')
    page.click('#filmsTab')
    page.set_viewport_size({'width':390,'height':840})
    page.screenshot(path=dest/'mobile.jpg',full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth-innerWidth')==0
    assert not issues,issues
    seen.update(issues=issues,html_sha256=sha('Prism.html'),browser=browser.version,
                brief_reload_reset='PASS',invalid_file='PASS',mobile_width='PASS',filter='6 of 20')
    browser.close()
print(json.dumps(seen,indent=2))
