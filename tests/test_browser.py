#!/usr/bin/env python3
"""End-user and accessibility regression suite for the built RC43.1 distribution.
Install requirements in an isolated environment; do not run against the old RC38 file.
"""
from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
import axe_selenium_python

ROOT=Path(__file__).resolve().parents[1]
URL=(ROOT/'dist'/'Signature-Lab-RC43.1.html').as_uri()
OUT=ROOT/'test-artifacts';OUT.mkdir(exist_ok=True)
AXE=(Path(axe_selenium_python.__file__).parent/'node_modules'/'axe-core'/'axe.min.js').read_text()
APP="document.querySelector('[x-data=app]')._x_dataStack[0]"
checks=[]
def check(name,condition,detail=None):
    if not condition:raise AssertionError(f'{name}: {detail if detail is not None else "failed"}')
    checks.append(name);print('PASS',name,(json.dumps(detail) if detail is not None else ''))
def a11y(page,name,required_clean=True):
    page.evaluate(AXE)
    violations=page.evaluate("""async()=>{const r=await axe.run(document,{resultTypes:['violations']});return r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))}))}""")
    (OUT/f'axe-{name}.json').write_text(json.dumps(violations,indent=2))
    check('a11y '+name,not violations if required_clean else True,violations)
def evaluate(page,expression,arg=None):
    return page.evaluate(expression) if arg is None else page.evaluate(expression,arg)
def observable(page):
    return page.evaluate(f"()=>{{const a={APP};return {{step:a.step,test:a.testNumber,result:a.resultState,required:a.reviewRequired,unsaved:a.hasUnsavedResponseWork,checked:a.sessionSummary.checked,unit:a.amountUnit,source:a.responseSourceLabel,error:a.parseProblem,notice:a.notice}}}}")
def confirm_review(page):
    check('generic review required',evaluate(page,f"()=>{APP}.reviewRequired"))
    check('intake blocked before output confirmation',not page.locator('.intake').is_visible())
    stage=evaluate(page,f"()=>{APP}.signStage")
    if stage=='transfer':
        page.get_by_role('button',name='I’ve opened it on my signer').click();page.wait_for_timeout(150)
        stage='compare'
    check('comparison stage reached',stage=='compare' and evaluate(page,f"()=>{APP}.signStage")=='compare')
    check('destination review visible before confirmation',page.locator('#output-review').is_visible())
    page.get_by_role('button',name='Yes, everything matches').click();page.wait_for_timeout(150)
    check('confirmation opens return stage directly',evaluate(page,f"()=>{APP}.signStage")=='return' and page.locator('.intake').is_visible())
def reference(page):
    return evaluate(page,f"()=>{APP}.variants[0].txHex")
def chromium_suite(p):
    b=p.chromium.launch(headless=True)
    page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:','blob:')) else None)
    page.goto(URL);page.wait_for_function("document.documentElement.dataset.appReady==='true'");page.wait_for_timeout(180)
    check('RC43.1 version',evaluate(page,f"()=>{APP}.releaseVersion")=='0.20.17-rc43.1')
    check('reference self-test',evaluate(page,f"()=>{APP}.referenceSelfCheck.checked")==48)
    a11y(page,'landing')
    page.get_by_role('button',name='Start test').click();page.wait_for_timeout(120)
    a11y(page,'wallet')
    page.get_by_role('button',name='Fingerprint matches, continue').click();page.wait_for_timeout(200)
    a11y(page,'sign-transfer')
    evaluate(page,f"()=>{APP}.setThemePreference('dark')");page.wait_for_timeout(80)
    a11y(page,'sign-transfer-dark')
    evaluate(page,f"()=>{APP}.setThemePreference('light')")
    page.get_by_role('button',name='I’ve opened it on my signer').click();page.wait_for_timeout(150)
    a11y(page,'sign-compare')
    confirm_review(page)
    check('sats first default',evaluate(page,f"()=>{APP}.amountUnit")=='sats')
    check('output list expanded',page.locator('#output-review').get_attribute('open') is not None)
    check('return stage shows intake only',evaluate(page,f"()=>{APP}.signStage")=='return' and not page.locator('.sign-layout').is_visible() and page.locator('.intake').is_visible())
    check('monospace technical font','mono' in evaluate(page,"getComputedStyle(document.querySelector('#summary-txid')).fontFamily.toLowerCase()"),evaluate(page,"getComputedStyle(document.querySelector('#summary-txid')).fontFamily"))
    a11y(page,'sign-return')
    tx=reference(page);evaluate(page,f"(tx)=>{APP}.acceptArtifact(tx)",tx);page.wait_for_timeout(260)
    check('raw reference match',evaluate(page,f"()=>{APP}.resultState")=='match')
    check('matched algorithm shown','RFC 6979' in page.locator('.matched-reference').inner_text())
    check('response source shown','Pasted result' in page.locator('.response-source').inner_text())
    a11y(page,'result')
    export=evaluate(page,f"()=>{{const a={APP};return {{seed:a.seed.value,evidence:a.exportEvidence(),history:a.exportHistory()}}}}")
    check('no mnemonic in evidence',export['seed'] not in json.dumps(export['evidence']))
    # Unsaved response: safe cancel, successful evidence download, then explicit discard.
    page.locator('#next-transaction').click();page.wait_for_timeout(120)
    check('replacement protected by dialog',page.locator('#response-replacement').evaluate('(d)=>d.open'))
    a11y(page,'response-replacement')
    page.get_by_role('button',name='Keep this test').click();
    check('cancel preserves result',evaluate(page,f"()=>{APP}.resultState")=='match')
    page.locator('#next-transaction').click()
    with page.expect_download() as info:page.locator('#response-replacement').get_by_role('button',name='Save test details',exact=True).click()
    info.value.save_as(OUT/'saved-current-evidence.json')
    check('successful download marks preserved',not evaluate(page,f"()=>{APP}.hasUnsavedResponseWork"))
    page.get_by_role('button',name='Continue without saving').click();page.wait_for_timeout(250)
    check('explicit discard advances',evaluate(page,f"()=>{APP}.testNumber")==2)
    check('new test has no stale result',evaluate(page,f"()=>{APP}.resultState")=='unverified')
    # Retention also satisfies the guard and creates directly downloadable public history evidence.
    confirm_review(page);page.locator('#retain-evidence-before-sign').check()
    evaluate(page,f"(tx)=>{APP}.acceptArtifact(tx)",reference(page));page.wait_for_timeout(250)
    check('retained response needs no discard warning',not evaluate(page,f"()=>{APP}.hasUnsavedResponseWork"))
    page.locator('#next-transaction').click();page.wait_for_timeout(200)
    check('retained response advances without prompt',evaluate(page,f"()=>{APP}.testNumber")==3 and not page.locator('#response-replacement').evaluate('(d)=>d.open'))
    evaluate(page,f"()=>{APP}.openWorkspace('session')");page.wait_for_timeout(180)
    check('history filter counts',evaluate(page,f"()=>{APP}.filteredSessionHistory.length")==2)
    page.locator('#session-view .session-history-filters').get_by_role('button',name='Differed',exact=True).click()
    page.wait_for_timeout(150)
    check('zero-result history filter',page.locator('.history-filter-empty').is_visible() and evaluate(page,f"()=>{APP}.filteredSessionHistory.length")==0,evaluate(page,f"()=>{APP}.historyFilter"))
    page.locator('#session-view .session-history-filters').get_by_role('button',name='All',exact=True).click();page.wait_for_timeout(150)
    retained=page.locator('.history-item .button-group:not([style*="display: none"]) > button',has_text='Save retained evidence')
    check('retained evidence link appears only for retained entry',retained.count()==1)
    page.locator('.history-item').nth(1).locator('details > summary').click()
    retained=page.get_by_role('button',name='Save retained evidence')
    check('retained evidence button becomes visible',retained.is_visible())
    with page.expect_download() as info:retained.click()
    retained_data=json.loads(info.value.path().read_text())
    check('retained download schema',retained_data['schema']=='tbw-signature-evidence-v1')
    a11y(page,'session-history')
    # All editor validators and non-nested remove actions.
    evaluate(page,f"()=>{APP}.showAdvancedSettings()");page.wait_for_timeout(180)
    check('no nested summary buttons',page.locator('.transaction-row > summary button').count()==0)
    page.locator('#locktime').fill('invalid');page.locator('#locktime').press('Tab');page.wait_for_timeout(180)
    check('locktime field validation',evaluate(page,f"()=>{APP}.lockTime.error") is not None and page.locator('#locktime').get_attribute('aria-invalid')=='true')
    # Rows after nested details are direct input/output lists; use scoped editor labels.
    input_row=page.locator('.row-list').nth(0).locator('.transaction-row').first
    output_row=page.locator('.row-list').nth(1).locator('.transaction-row').first
    input_row.locator('summary').click()
    if output_row.get_attribute('open') is None:output_row.locator('summary').click()
    field_cases=[
      (input_row.locator('input').nth(0),'bad','input','utxoId'),
      (input_row.locator('input').nth(1),'-1','input','amount'),
      (input_row.locator('input').nth(2),'bad','input','pathSuffix'),
      (input_row.locator('input').nth(3),'-1','input','sequence'),
      (output_row.locator('input').nth(0),'0','output','amount'),
      (output_row.locator('input').nth(1),'not-an-address','output','dest')]
    for field,value,scope,kind in field_cases:
        field.fill(value);field.press('Tab');page.wait_for_timeout(80)
        error=evaluate(page,f"(k)=>{{const a={APP};return k[0]==='output'?a.outputs[0][k[1]].error:a.inputs[0][k[1]].error}}",[scope,kind])
        check(f'field validation {kind}',error is not None,error)
        check(f'aria invalid {kind}',field.get_attribute('aria-invalid')=='true')
    check('remove action exists in expanded input editor',input_row.get_by_role('button',name='Remove input 1').count()==1)
    a11y(page,'advanced-editor-invalid')
    evaluate(page,f"()=>{APP}.randomizeTransaction('small')");page.wait_for_timeout(220);confirm_review(page)
    # Native binary file and local-only filename.
    raw=reference(page)
    if evaluate(page,f"()=>{APP}.retentionStatus.enabled"):page.locator('#retain-evidence-before-sign').uncheck()
    page.locator('input[type=file]').set_input_files({'name':'signed-response.bin','mimeType':'application/octet-stream','buffer':bytes.fromhex(raw)})
    page.wait_for_function(f"()=>{APP}.resultState==='match'")
    check('binary file import',evaluate(page,f"()=>{APP}.report().submissionMethod")=='file')
    check('file source label','signed-response.bin' in evaluate(page,f"()=>{APP}.responseSourceLabel"))
    file_evidence=evaluate(page,f"()=>{APP}.exportEvidence()")
    check('filename not exported','fileName' not in file_evidence['submission'] and 'signed-response.bin' not in json.dumps(file_evidence))
    page.locator('#next-transaction').click()
    page.get_by_role('button',name='Continue without saving').click();page.wait_for_timeout(200);confirm_review(page)
    # Oversized filename and recovery guidance, followed by unverified pasted-data protection.
    page.locator('input[type=file]').set_input_files({'name':'too-large.psbt','mimeType':'application/octet-stream','buffer':b'0'*(512*1024+1)})
    page.wait_for_function(f"()=>{APP}.resultState==='incomplete'");page.wait_for_timeout(120)
    check('oversized source label','too-large.psbt' in evaluate(page,f"()=>{APP}.responseSourceLabel"))
    check('actionable oversized advice','smaller PSBT' in evaluate(page,f"()=>{APP}.recoveryAdvice"))
    page.get_by_role('button',name='Retry same transaction').click();page.get_by_role('button',name='Paste signed result').click()
    page.locator('#artifact').fill('unverified response text');page.wait_for_timeout(100)
    page.evaluate(f"()=>{APP}.randomizeTransaction()")
    check('unverified pasted response guarded',page.locator('#response-replacement').evaluate('(d)=>d.open'))
    page.get_by_role('button',name='Keep this test').click()
    check('unverified text preserved',page.locator('#artifact').input_value()=='unverified response text')
    # A clean page supports examples and responsive matrices without carrying test state.
    demo=b.new_page(viewport={'width':1000,'height':850})
    demo.goto(URL);demo.wait_for_function("document.documentElement.dataset.appReady==='true'")
    demo.get_by_role('button',name='View recorded example').click();demo.wait_for_timeout(220)
    check('recorded example remains mismatch',evaluate(demo,f"()=>!!{APP}.demonstration.analysis && !{APP}.demonstration.analysis.matched"))
    a11y(demo,'example-dialog');demo.close()
    check('no page errors',not errors,errors);check('no external requests',not external,external)
    # Responsive checks include the newly visible required review.
    for width in [320,360,390,480,768,1024]:
        q=b.new_page(viewport={'width':width,'height':844})
        q.goto(URL);q.wait_for_function("document.documentElement.dataset.appReady==='true'")
        q.get_by_role('button',name='Start test').click();q.get_by_role('button',name='Fingerprint matches',exact=False).click();q.wait_for_timeout(180)
        dimensions=q.evaluate("()=>({width:innerWidth,scroll:document.documentElement.scrollWidth})")
        check(f'responsive {width}px',dimensions['scroll']<=width,dimensions)
        if width==390:
            check('mobile starts at transfer stage',evaluate(q,f"()=>{APP}.signStage")=='transfer')
            check('mobile comparison details hidden during transfer',not q.locator('.transaction-summary').is_visible())
            q.screenshot(path=str(OUT/'mobile-transfer.png'),full_page=True)
            q.get_by_role('button',name='I’ve opened it on my signer').click();q.wait_for_timeout(150)
            check('mobile comparison shows destinations',q.locator('#output-review').is_visible())
            check('request QR no longer animates in comparison',not evaluate(q,f"()=>{APP}.showTransactionQr"))
            q.screenshot(path=str(OUT/'mobile-compare.png'),full_page=True)
            confirm_review(q)
            a11y(q,'mobile-return')
            q.screenshot(path=str(OUT/'mobile-return.png'),full_page=True)
        q.close()
    b.close()

def novice_safety_suite(p):
    b=p.chromium.launch(headless=True);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(URL);page.wait_for_function("document.documentElement.dataset.appReady==='true'")
    page.get_by_role('button',name='Start test').click();page.get_by_role('button',name='Fingerprint matches, continue').click();page.wait_for_timeout(150)
    page.get_by_role('button',name='I’ve opened it on my signer').click();page.wait_for_timeout(120)
    page.get_by_role('button',name='Something doesn’t match').click();page.wait_for_timeout(120)
    check('difference stops the request',evaluate(page,f"()=>{APP}.reviewStopped") and not page.locator('.intake').is_visible())
    check('difference is a review event, not a signature result',evaluate(page,f"()=>{APP}.resultState")=='unverified' and evaluate(page,f"()=>{APP}.sessionHistory[0].type")=='screen-stop')
    a11y(page,'stopped-comparison')
    page.get_by_role('button',name='Start a new test',exact=True).click();page.wait_for_timeout(180)
    check('stopped request can be replaced safely',evaluate(page,f"()=>{APP}.signStage")=='transfer' and not evaluate(page,f"()=>{APP}.reviewStopped"))
    confirm_review(page)
    evaluate(page,f"()=>{APP}.scan.active=true")
    evaluate(page,f"async()=>await {APP}.goToSignStage('compare')")
    check('backtracking releases simulated active camera',not evaluate(page,f"()=>{APP}.scan.active"))
    evaluate(page,f"async()=>await {APP}.goToSignStage('return')")
    check('confirmed review can return after interrupted capture',evaluate(page,f"()=>{APP}.signStage")=='return')
    check('novice safety suite no page errors',not errors,errors)
    b.close()

def guided_suite(p):
    b=p.chromium.launch(headless=True);page=b.new_page(accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(URL);page.wait_for_function("document.documentElement.dataset.appReady==='true'")
    page.get_by_role('button',name='Start test').click();page.get_by_role('button',name='Fingerprint matches, continue').click();page.wait_for_timeout(180)
    evaluate(page,f"()=>{APP}.openWorkspace('advanced')");page.wait_for_timeout(120)
    page.locator('#guided-setup > summary').click();page.locator('#session-count').fill('2')
    page.locator('#start-guided-session').click();page.wait_for_timeout(250)
    status=evaluate(page,f"()=>{APP}.guidedStatus")
    check('guided plan starts at case one',status['current']==1 and status['requested']==2 and status['active'],status)
    for case in (1,2):
        confirm_review(page)
        evaluate(page,f"(tx)=>{APP}.acceptArtifact(tx)",reference(page));page.wait_for_timeout(260)
        check(f'guided case {case} verified',evaluate(page,f"()=>{APP}.resultState")=='match')
        if case==1:
            check('guided matching case waits for evidence decision',evaluate(page,f"()=>{APP}.guidedStatus.phase")=='ready')
            page.locator('#next-transaction').click();page.wait_for_timeout(100)
            check('guided case replacement guarded',page.locator('#response-replacement').evaluate('(d)=>d.open'))
            with page.expect_download() as info:page.locator('#response-replacement').get_by_role('button',name='Save test details',exact=True).click()
            page.get_by_role('button',name='Continue without saving').click();page.wait_for_timeout(250)
            status=evaluate(page,f"()=>{APP}.guidedStatus")
            check('guided plan advances after saved evidence',status['current']==2 and status['phase']=='receiving',status)
    check('guided plan completes both cases',evaluate(page,f"()=>{APP}.guidedStatus.phase")=='complete')
    page.locator('.guided-status > summary').first.click();page.locator('.guided-end > summary').click();page.locator('#session-end-reason').fill('Guided regression complete')
    page.locator('#end-guided-session').click();page.wait_for_timeout(150)
    check('guided plan ends explicitly',evaluate(page,f"()=>{APP}.guidedStatus.phase")=='ended')
    evaluate(page,f"()=>{APP}.openWorkspace('session')");page.wait_for_timeout(100)
    page.locator('.guided-status > summary').first.click()
    with page.expect_download() as info:page.get_by_role('button',name='Save session report').click()
    report=json.loads(info.value.path().read_text())
    check('guided report preserves requested count and ending',report['plan']['requested']==2 and report['status']['phase']=='ended')
    check('guided suite no page errors',not errors,errors)
    b.close()

def webkit_suite(p):
    b=p.webkit.launch(headless=True);page=b.new_page(viewport={'width':1280,'height':900},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(URL);page.wait_for_function("document.documentElement.dataset.appReady==='true'")
    page.get_by_role('button',name='Start test').click();page.get_by_role('button',name='Fingerprint matches, continue').click();page.wait_for_timeout(200);confirm_review(page)
    raw=reference(page);page.locator('input[type=file]').set_input_files({'name':'webkit-signed.bin','mimeType':'application/octet-stream','buffer':bytes.fromhex(raw)})
    page.wait_for_function(f"()=>{APP}.resultState==='match'")
    check('WebKit binary verification',evaluate(page,f"()=>{APP}.resultState")=='match')
    with page.expect_download() as info:page.locator('#summary-export').click()
    summary=json.loads(info.value.path().read_text())
    check('WebKit summary download',summary['schema']=='tbw-signature-result-v2' and summary['version']=='0.20.17-rc43.1')
    page.locator('#next-transaction').click();check('WebKit replacement dialog',page.locator('#response-replacement').evaluate('(d)=>d.open'))
    page.get_by_role('button',name='Continue without saving').click();page.wait_for_timeout(160)
    evaluate(page,f"()=>{APP}.showAdvancedSettings()");page.wait_for_timeout(100)
    page.locator('#locktime').fill('bad');page.locator('#locktime').press('Tab');page.wait_for_timeout(100)
    check('WebKit field validation',evaluate(page,f"()=>{APP}.lockTime.error") is not None)
    # System/Light/Dark controls and native settings disclosure.
    page.locator('#tbw-settings > summary').click()
    a11y(page,'settings-theme')
    page.locator('.theme-choice').get_by_role('button',name='Dark',exact=True).click()
    check('WebKit explicit dark theme',evaluate(page,f"()=>{APP}.themeMode")=='dark')
    page.locator('.theme-choice').get_by_role('button',name='System',exact=True).click()
    check('WebKit system theme restored',evaluate(page,f"()=>{APP}.themePreference")=='system')
    check('WebKit no page errors',not errors,errors)
    page.screenshot(path=str(OUT/'webkit-advanced.png'),full_page=True)
    b.close()

if __name__=='__main__':
    with sync_playwright() as p:
        chromium_suite(p);print('CHROMIUM SUITE COMPLETE')
        novice_safety_suite(p);print('NOVICE SAFETY SUITE COMPLETE')
        guided_suite(p);print('GUIDED SUITE COMPLETE')
        webkit_suite(p);print('WEBKIT SUITE COMPLETE')
    (OUT/'browser-checks.json').write_text(json.dumps({'version':'0.20.17-rc43.1','checks':checks},indent=2)+'\n')
    print(f'{len(checks)} checks passed')
