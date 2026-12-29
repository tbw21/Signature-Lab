"""Offline RC43.1 browser tasks. Uses a new disposable wallet for each pre-setup case."""
import base64, ctypes as ct, hashlib, io, json, statistics, time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'test-artifacts'
OUT.mkdir(exist_ok=True)
DIST=ROOT/'dist'
HTML=DIST/'Signature-Lab-RC43.1.html'
APP="document.querySelector('[x-data=app]')._x_dataStack[0]"
CASES=['change','self','inputs','below','at','above','krux','nearIndex','farIndex','nearKrux','farKrux']
WIDTHS=[320,390,768,850,851,1024,1366,1440,1920,2364]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(expr,arg=None):return page.evaluate('(arg)=>{const a='+APP+';return '+expr+'}',arg)
def shot(name):page.screenshot(path=str(OUT/(name+'.png')),full_page=True,animations='disabled')
def open_app():
    page.goto('about:blank')
    page.goto(HTML.as_uri()+'#test-wallet')
    page.wait_for_function("document.documentElement.dataset.appReady==='true'")
def show_profile():
    page.locator('#tbw-settings > summary').click()
    page.locator('.tbw-drawer-workspace button').filter(has_text='Advanced testing').click()
    if not page.locator('#device-notes').evaluate('el=>el.open'):
        page.locator('#device-notes > summary').click()
def preset(case,before):
    model,version=('Krux','26.11.0') if case in ('inputs','nearKrux','farKrux','krux') else ('SeedSigner','0.8.8')
    initial=js('a.testNumber')
    prior=js('a.screenReview?.requestSha256')
    if before:page.locator('.profile-link').click()
    else:show_profile()
    page.locator('#device').select_option(model)
    page.locator('#firmware').fill(version)
    page.locator('#screen-case').select_option(case)
    page.locator('.device-cases button').click()
    assert js('a.testNumber')==initial+1
    assert js('a.step')==(1 if before else 2)
    if before:page.locator('#wallet-loaded').click()
    page.locator('.sign-layout canvas').wait_for(state='visible')
    assert js('a.signStage')=='transfer' and js('a.screenReview.observation')=='unchecked'
    assert js('a.reviewRequired && !a.screenReady && a.showTransactionQr')
    assert not page.locator('#screen-check').is_visible() and not page.locator('.intake').is_visible()
    sha=js('a.screenReview.requestSha256')
    assert sha!=prior and sha==hashlib.sha256(base64.b64decode(js('a.psbtBase64'))).hexdigest()
    assert js('a.screenReview.profile')==model+' '+version
    e=js('a.screenReview.expected')
    assert ('high_fee' in e)==(case in ('above','krux'))
    assert ('unverified_inputs' in e)==(case=='inputs')
    assert ('distant_address' in e)==(case=='farKrux')
    assert ('change_address_index_beyond_window' in e)==(case=='farIndex')
    assert js("a.confirmSignerScreen()") is False
    return {'case':case,'timing':'before' if before else 'after','model':model,'warnings':e}
def compare():
    page.locator('.transfer-footer button.confirmation-primary').click()
    page.locator('#output-review').wait_for(state='visible')
    page.wait_for_function("document.getElementById('output-review').open")
    assert js("a.signStage==='compare' && !a.showTransactionQr && !a.screenReady")
    assert not page.locator('.intake').is_visible()
    last=page.locator('#output-review .review-output').last.bounding_box()
    button=page.locator('#screen-check .signer-confirmation .confirmation-primary')
    assert button.is_enabled() and last['y']+last['height']<=button.bounding_box()['y']+1
    return button
def fits():
    return page.evaluate('document.documentElement.scrollWidth<=innerWidth')
def qr_sample(mode,width):
    page.set_viewport_size(dict(width=width,height=1000))
    page.wait_for_timeout(150)
    frame=page.locator('.sign-layout .qr-frame')
    frame.scroll_into_view_if_needed()
    box=frame.bounding_box()
    size=page.locator('.sign-layout canvas').bounding_box()
    assert size['width']>=min(250,width-70) and abs(size['width']-size['height'])<1,(width,size)
    parent=page.locator('.sign-layout').bounding_box()
    assert abs((size['x']+size['width']/2)-(parent['x']+parent['width']/2))<2,(width,size,parent)
    assert fits() and box['x']>=0 and box['x']+box['width']<=width
    readings=set()
    expected=js('a.psbtQrFrameCount')
    end=time.monotonic()+max(4,expected*1.1)
    while len(readings)<expected and time.monotonic()<end:
        raw=page.screenshot(clip=box)
        try:
            part=read_png('data:,'+base64.b64encode(raw).decode())
        except AssertionError:
            page.wait_for_timeout(85)
            continue
        assert part.upper().startswith(b'UR:CRYPTO-PSBT/' if mode=='ur' else b'B$')
        readings.add(part)
        if len(readings)<expected:page.wait_for_timeout(110)
    assert len(readings)==expected and expected>0,(mode,width,expected,len(readings))
    if width in (320,850,851,1440) and mode=='ur':shot('send-'+str(width))
    return dict(width=width,format=mode,canvas=round(size['width'],2),decoded=len(readings),expected=expected)
z=ct.CDLL('libzbar.so.0')
P=ct.c_void_p;I=ct.c_int;U=ct.c_uint
def zfn(name,out,*ins):
 f=getattr(z,'zbar_'+name);f.argtypes=ins;f.restype=out;return f
scanner=zfn('image_scanner_create',P)()
zfn('image_scanner_set_config',I,P,I,I,I)(scanner,0,0,0)
zfn('image_scanner_set_config',I,P,I,I,I)(scanner,64,0,1)
def read_png(url):
 img=Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('L')
 p=zfn('image_create',P)(); buf=img.tobytes()
 try:
  zfn('image_set_format',None,P,ct.c_ulong)(p,int.from_bytes(b'Y800','little'))
  zfn('image_set_size',None,P,U,U)(p,*img.size)
  zfn('image_set_data',None,P,ct.c_char_p,ct.c_ulong,P)(p,buf,len(buf),None)
  assert zfn('scan_image',I,P,P)(scanner,p)==1
  symbol=zfn('image_first_symbol',P,P)(p)
  return zfn('symbol_get_data',ct.c_char_p,P)(symbol)
 finally:zfn('image_destroy',None,P)(p)
if not __debug__:raise SystemExit('Enable Python assertions')
errors=[];external=[];routes=[];scans=[];timings=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    page=browser.new_page(viewport=dict(width=320,height=660),offline=True,accept_downloads=True)
    page.set_default_timeout(10000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','blob:','data:')) else None)
    page.goto((DIST/'index.html').as_uri())
    assert fits() and page.locator('.top .brand').bounding_box()['height']<54 and page.locator('.nav-cta').bounding_box()['height']>=44
    assert page.locator('.short-name').is_visible()
    shot('public-320')
    assert page.locator('footer a[target=_blank]').get_attribute('href')=='https://github.com/tbw21/Signature-Lab'
    # Test the actual web download flow from a loopback-only static host.
    # file:// origins can open a local sibling instead of firing a download.
    from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
    from threading import Thread
    from functools import partial
    with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(DIST))) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        host='http://127.0.0.1:'+str(server.server_port)+'/'
        try:
            for engine in (browser,pw.webkit.launch(headless=True)):
                web=engine.new_page(accept_downloads=True)
                seen=[]
                web.on('request',lambda r:seen.append(r.url))
                web.goto(host+'index.html')
                for name in (HTML.name,'SHA256SUMS.txt'):
                    with web.expect_download() as e:web.locator('a[download="'+name+'"]').click()
                    assert digest(e.value.path())==digest(DIST/name)
                assert all(x.startswith(host) or x.startswith('data:') for x in seen)
                web.close()
                if engine!=browser:engine.close()
        finally:server.shutdown()
    page.locator('.bottom-cta a').click()
    page.locator('#attack-example[open]').wait_for()
    assert js('a.sessionHistory.length')==0
    page.keyboard.press('Escape')
    page.set_viewport_size(dict(width=1366,height=850))
    for case in CASES:
        open_app()
        routes.append(preset(case,True))
        compare()
    for case in CASES:
        routes.append(preset(case,False))
        button=compare()
    show_profile()
    page.locator('#firmware').fill('unknown')
    page.locator('.device-cases').wait_for(state='hidden')
    assert js('a.profile') is None and not page.locator('.device-cases').is_visible()
    page.locator('#device').select_option('SeedSigner')
    page.locator('#firmware').fill('0.8.8')
    page.locator('#screen-case').select_option('above')
    page.locator('.device-cases button').click()
    page.locator('.sign-layout canvas').wait_for()
    request=js('a.screenReview.requestSha256')
    for mode in ('ur','bbqr'):
        if mode!='ur':
            page.locator('.transfer-options summary').click()
            page.locator('button[data-qr-mode=bbqr]').click()
            page.locator('.transfer-options summary').click()
            page.wait_for_function(APP+".psbtQrMode==='bbqr'")
        for width in WIDTHS:
            scans.append(qr_sample(mode,width))
            assert js('a.screenReview.requestSha256')==request
    for width in (1440,320):
        page.set_viewport_size(dict(width=width,height=870))
        button=compare()
        page.locator('#output-review summary').click()
        page.wait_for_function("!document.getElementById('output-review').open && document.querySelector('#screen-check .signer-confirmation .confirmation-primary').disabled")
        assert not button.is_enabled() and js('a.confirmSignerScreen()') is False and not page.locator('.intake').is_visible()
        shot('collapsed-'+str(width))
        page.locator('#output-review summary').click()
        page.wait_for_function("!document.querySelector('#screen-check .signer-confirmation .confirmation-primary').disabled")
        assert button.is_enabled() and fits()
        label=page.locator('.main-scenario>span')
        assert label.is_visible() and label.evaluate('e=>parseFloat(getComputedStyle(e).fontSize)>=14')
        shot('compare-'+str(width))
        if width==1440:page.locator('.stage-back button').click()
    button.click()
    assert js("a.signStage==='return'&&a.screenReady")
    page.locator('#retain-evidence-before-sign').check()
    page.locator('input[type=file]').set_input_files({'name':'test.bin','mimeType':'application/octet-stream','buffer':bytes.fromhex(js('a.variants[0].txHex'))})
    page.wait_for_function(APP+".resultState==='match'")
    assert js('a.resultReview.requestSha256')==request and js('a.resultReview.attested') is False
    data=js('a.exportSessionEvidence()')
    assert js('a.seed.value') not in json.dumps(data)
    (OUT/'session-private.json').write_text(json.dumps(data))
    assert 'A match does not rule out seed leakage' in page.locator('.result-limit:visible').inner_text()
    assert page.locator('#export').inner_text()=='Save test details'
    assert page.locator('#summary-export').inner_text()=='Save basic summary'
    shot('result-320')
    before=js('[a.testNumber,a.sessionHistory.length,a.psbtBase64,a.resultState,a.walletFingerprint]')
    for view in ['session','test','advanced','test']*3:
        elapsed=page.evaluate("""async view=>{const a=document.querySelector('[x-data=app]')._x_dataStack[0];
            const start=performance.now();await a.openWorkspace(view);
            await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));return performance.now()-start}""",view)
        timings.append(round(elapsed,1))
        assert js('[a.testNumber,a.sessionHistory.length,a.psbtBase64,a.resultState,a.walletFingerprint]')==before
    assert not errors and not external,(errors,external)
    result={'htmlSha256':digest(HTML),'introSha256':digest(DIST/'index.html'),'browser':browser.version,'complete':True,
        'routes':routes,'renderedQr':scans,'externalRequests':0,'pageErrors':0,'downloadChecks':4,
        'warmNavigation':{'twoFrameMs':timings,'medianMs':statistics.median(timings),'maxMs':max(timings),'statePreserved':True},
        'confirmationBlockedWhenCollapsed':[1440,320],'physicalHardware':False}
    browser.close()
    (OUT/'rc43.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS 22 preset routes, 20 QR samples, disclosure, downloads, retained result and warm navigation')
