#!/usr/bin/env python3
"""Public introduction, deep-link routing, and premium-layout regression tests."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
import axe_selenium_python
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';OUT=ROOT/'test-artifacts'
AXE=(Path(axe_selenium_python.__file__).parent/'node_modules'/'axe-core'/'axe.min.js').read_text()
APP="document.querySelector('[x-data=app]')._x_dataStack[0]"
checks=[]
def check(name,condition,detail=None):
    if not condition:raise AssertionError(f'{name}: {detail}')
    checks.append(name);print('PASS',name)
def a11y(page,name):
    page.evaluate(AXE)
    issues=page.evaluate("""async()=>{const r=await axe.run(document,{resultTypes:['violations']});return r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))}))}""")
    (OUT/f'axe-presentation-{name}.json').write_text(json.dumps(issues,indent=2)+'\n')
    check('a11y '+name,not issues,issues)
def errors_for(page):
    errors=[];requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('file:','blob:','data:')) else None)
    return errors,requests
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    for width in [320,390,480,768,1024,1440,2364]:
        page=b.new_page(viewport={'width':width,'height':1000});errors,requests=errors_for(page)
        page.goto((DIST/'index.html').as_uri());page.wait_for_timeout(120)
        dimensions=page.evaluate('()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth})')
        check(f'awareness responsive {width}',dimensions['scrollWidth']<=width,dimensions)
        if width in (390,1440):
            a11y(page,f'awareness-{width}')
            page.screenshot(path=str(OUT/f'public-intro-{"desktop" if width==1440 else "mobile"}.png'),full_page=True)
        check(f'awareness no runtime errors {width}',not errors,errors)
        check(f'awareness no automatic network {width}',not requests,requests)
        page.close()
    # The public start action must reach the real wallet setup without a second intro screen.
    page=b.new_page(viewport={'width':1280,'height':900});errors,requests=errors_for(page)
    page.goto((DIST/'index.html').as_uri())
    intro_logo=page.locator('.brand-icon').get_attribute('src')
    page.get_by_role('link',name='Test my signer').click();page.wait_for_function("document.documentElement.dataset.appReady==='true'");page.wait_for_timeout(120)
    app_logo=page.locator('.brand-mark').get_attribute('src')
    matching_logo=intro_logo==app_logo and app_logo.startswith('data:image/png;base64,') and page.locator('.brand-mark').evaluate('img=>img.complete&&img.naturalWidth>0')
    check('intro and app use identical loaded wheel logo',matching_logo)
    check('successful application module parses',page.evaluate("()=>{new Function(document.querySelector('script[type=module]').textContent);return true;}"))
    route=page.evaluate(f"()=>({{step:{APP}.step,dismissed:{APP}.landingDismissed,dialog:document.getElementById('attack-example').open,version:{APP}.releaseVersion}})")
    check('public wallet route enters actual setup',route['step']==1 and route['dismissed'] and not route['dialog'],route)
    check('public wallet route uses RC43.1',route['version']=='0.20.17-rc43.1',route)
    page.screenshot(path=str(OUT/'public-route-wallet.png'),full_page=True)
    # Published-example action opens the actual engine-backed demonstration.
    page.goto((DIST/'index.html').as_uri());page.locator('.hero').get_by_role('link',name='View recorded example').click();page.wait_for_function("document.documentElement.dataset.appReady==='true'");page.wait_for_timeout(160)
    example=page.evaluate(f"()=>({{open:document.getElementById('attack-example').open,valid:{APP}.demonstration.analysis?.evidence?.signaturesVerified,matched:{APP}.demonstration.analysis?.matched,checked:{APP}.sessionSummary.checked}})")
    check('public example route opens actual demonstration',example['open'] and example['valid']==2 and not example['matched'],example)
    check('published example does not alter the session',example['checked']==0,example)
    page.screenshot(path=str(OUT/'public-route-example.png'),full_page=True)
    a11y(page,'real-recorded-example')
    check('production links no runtime errors',not errors,errors)
    check('production links no automatic network',not requests,requests)
    # Exercise actual workflow presentation, including a deliberate ultrawide result footer.
    page.goto((DIST/'Signature-Lab-RC43.1.html').as_uri()+'#test-wallet');page.wait_for_function("document.documentElement.dataset.appReady==='true'")
    check('workflow navigation closes the example dialog',not page.locator('#attack-example').evaluate('(d)=>d.open'))
    page.get_by_role('button',name='Fingerprint matches, continue').click();page.wait_for_timeout(150)
    page.get_by_role('button',name='I’ve opened it on my signer').click();page.wait_for_timeout(150)
    page.get_by_role('button',name='Yes, everything matches').click();page.wait_for_timeout(150)
    returned=page.evaluate(f"()=>{APP}.variants[0].txHex")
    page.evaluate(f"tx=>{APP}.acceptArtifact(tx)",returned);page.wait_for_timeout(200)
    page.set_viewport_size({'width':2364,'height':1000});page.wait_for_timeout(120)
    group=page.evaluate("""()=>{const p=document.querySelector('.result-actions'),bounds=p.getBoundingClientRect();
      const buttons=[...p.querySelectorAll(':scope > button')].map(b=>{const s=getComputedStyle(b),r=b.getBoundingClientRect();return {id:b.id,grow:s.flexGrow,left:r.left,right:r.right,width:r.width}});
      const left=Math.min(...buttons.map(b=>b.left)),right=Math.max(...buttons.map(b=>b.right));
      return {viewport:innerWidth,scroll:document.documentElement.scrollWidth,parentWidth:bounds.width,groupWidth:right-left,buttons};}""")
    check('ultrawide results actions do not grow',all(item['grow']=='0' for item in group['buttons']),group)
    check('ultrawide results actions form a coherent group',group['groupWidth']<group['parentWidth']*.7,group)
    check('ultrawide results actions stay on screen',group['scroll']<=group['viewport'],group)
    page.screenshot(path=str(OUT/'public-app-results-wide.png'),full_page=True)
    a11y(page,'ultrawide-results')
    page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(100)
    sizes=page.locator('.result-actions > button').evaluate_all("buttons=>buttons.map(b=>({id:b.id,width:b.getBoundingClientRect().width,parent:b.parentElement.getBoundingClientRect().width}))")
    check('mobile results actions stack coherently',all(abs(item['width']-item['parent'])<1 for item in sizes),sizes)
    page.screenshot(path=str(OUT/'public-app-results-mobile.png'),full_page=True)
    page.close();b.close()
(OUT/'presentation-results.json').write_text(json.dumps({'checks':checks},indent=2)+'\n')
print(f'{len(checks)} presentation checks passed')
