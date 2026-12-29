#!/usr/bin/env python3
"""Large-wallet, long-data, extreme viewport, text-scaling and forced-colors checks."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
import axe_selenium_python
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'test-artifacts'
AXE=(Path(axe_selenium_python.__file__).parent/'node_modules'/'axe-core'/'axe.min.js').read_text()
APP="document.querySelector('[x-data=app]')._x_dataStack[0]"
checks=[]
def check(name,condition,detail=None):
    if not condition:raise AssertionError(f'{name}: {detail}')
    checks.append(name);print('PASS',name)
def a11y(page,name):
    page.evaluate(AXE)
    issues=page.evaluate("""async()=>{const r=await axe.run(document,{resultTypes:['violations']});return r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))}))}""")
    (OUT/f'axe-stress-{name}.json').write_text(json.dumps(issues,indent=2)+'\n')
    check('a11y '+name,not issues,issues)
def overflow(page,label):
    data=page.evaluate("""()=>{const view=innerWidth;return {view,scroll:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll('button,a,input,select,textarea,summary')].filter(el=>el.offsetParent!==null).map(el=>{const r=el.getBoundingClientRect();return {id:el.id,cls:typeof el.className==='string'?el.className:'',text:(el.getAttribute('aria-label')||el.textContent||'').trim().slice(0,90),left:r.left,right:r.right}}).filter(el=>el.right>view+1||el.left<-1).slice(0,12)}}""")
    check(label,data['scroll']<=data['view'] and not data['overflow'],data)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True);errors=[]
    page=b.new_page(viewport={'width':390,'height':844});page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'dist'/'Signature-Lab-RC43.1.html').as_uri());page.wait_for_function("document.documentElement.dataset.appReady==='true'")
    page.get_by_role('button',name='Start test').click();page.get_by_role('button',name='24 words').click();page.wait_for_timeout(220)
    page.get_by_role('button',name='Show 24 test words').click();page.wait_for_timeout(150)
    check('24-word wallet generates',page.evaluate(f"()=>{APP}.seed.value.split(' ').length") == 24)
    overflow(page,'24-word wallet phone layout')
    page.screenshot(path=str(OUT/'wallet-24-mobile.png'),full_page=True)
    page.locator('#wallet-loaded').click();page.wait_for_timeout(150)
    # Use the same page with a deterministic 20x20 public test fixture. These are disposable,
    # mathematically ordinary test requests, not imported external wallets or personal data.
    page.evaluate(f"""()=>{{const a={APP},dest=a.outputs[0].dest.value;a.inputs=Array.from({{length:20}},(_,i)=>({{id:3000+i,utxoId:{{value:i.toString(16).padStart(64,'0')+':'+i,error:null}},amount:{{value:'2100000',error:null}},pathSuffix:{{value:'0h/0/'+i,error:null}},sequence:{{value:'4294967293',error:null}}}}));a.outputs=Array.from({{length:20}},(_,i)=>({{id:4000+i,amount:{{value:'1000',error:null}},dest:{{value:dest,error:null}}}}));a.lockTime.value='0';a.psbtVersion='2';a.invalidate();a.recompute({{explicit:true}});}}""")
    check('20x20 request builds',page.evaluate(f"()=>{APP}.transactionReady && {APP}.inputs.length===20 && {APP}.outputs.length===20"))
    page.evaluate(f"()=>{APP}.showAdvancedSettings()");page.wait_for_timeout(150)
    input_row=page.locator('.row-list').first.locator('.transaction-row').last
    output_row=page.locator('.row-list').nth(1).locator('.transaction-row').last
    input_row.locator('summary').click();output_row.locator('summary').click()
    check('all 20 editor rows exist',page.locator('.row-list').first.locator('.transaction-row').count()==20 and page.locator('.row-list').nth(1).locator('.transaction-row').count()==20)
    for width in [320,390,768,1440,2364]:
        page.set_viewport_size({'width':width,'height':950});page.wait_for_timeout(130)
        overflow(page,f'20x20 advanced layout {width}')
    a11y(page,'advanced-20x20')
    page.set_viewport_size({'width':1440,'height':1000});page.wait_for_timeout(100)
    page.screenshot(path=str(OUT/'advanced-20x20-desktop.png'),full_page=True)
    # Large type must also remain within the page, not merely fit nominal font sizes.
    baseline=page.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
    for percent in [200,400]:
        page.evaluate("p=>document.documentElement.style.setProperty('font-size',p+'%','important')",percent)
        assert page.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")>=baseline*percent/100
        page.wait_for_timeout(120);overflow(page,f'advanced large text {percent}%')
        if percent==400:page.evaluate("document.documentElement.style.removeProperty('font-size')")
    page.emulate_media(forced_colors='active');page.wait_for_timeout(100)
    overflow(page,'forced-colors large data')
    page.emulate_media(forced_colors='none')
    # Verify that the large request remains a valid, fully checked result, not just a styled form.
    page.evaluate(f"()=>{APP}.openWorkspace('test')");page.wait_for_timeout(120)
    page.get_by_role('button',name='I’ve opened it on my signer').click();page.wait_for_timeout(100)
    assert page.locator('#output-review .review-output').count()==20
    assert page.locator('#output-review').bounding_box()['y']+page.locator('#output-review').bounding_box()['height']<=page.locator('#screen-check').bounding_box()['y']
    page.get_by_role('button',name='Yes, everything matches').click();page.wait_for_timeout(120)
    reference=page.evaluate(f"()=>{APP}.variants[0].txHex")
    page.evaluate(f"tx=>{APP}.acceptArtifact(tx)",reference);page.wait_for_timeout(250)
    result=page.evaluate(f"()=>({{state:{APP}.resultState,count:{APP}.analysis?.evidence?.signaturesVerified}})")
    check('20-input reference verification completes',result['state']=='match' and result['count']==20,result)
    page.set_viewport_size({'width':2364,'height':1000});page.wait_for_timeout(100)
    count_flags=page.evaluate("()=>({scroll:document.documentElement.scrollWidth,width:innerWidth})")
    check('20-input result remains on screen',count_flags['scroll']<=count_flags['width'],count_flags)
    page.screenshot(path=str(OUT/'results-20x20-wide.png'),full_page=True)
    check('stress no runtime errors',not errors,errors)
    b.close()
(OUT/'stress-results.json').write_text(json.dumps({'checks':checks},indent=2)+'\n')
print(f'{len(checks)} stress checks passed')
