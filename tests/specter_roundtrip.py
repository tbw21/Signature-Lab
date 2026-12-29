"""Specter DIY 1.10.5 native test adapter. Generated disposable requests only."""
import sys,os,base64,json,tempfile,io,hashlib,tarfile,subprocess,argparse
from pathlib import Path
if not __debug__: raise RuntimeError('Assertions must be enabled')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'specter':'89d7c61ef422c251fa4ae4a226faec16a0e9bd156fff4a3989a537f1e617a904',
      'embit':'29e900d49f98a482035ca4cbe615f75cff50b30029348e41a4ea5a4f7dcbef28'}
def vendor():
    # Keep upstream platform imports and the temporary test keystore out of the browser runner.
    root=Path.cwd()
    src=root/'specter-diy-1.10.5'
    sys.path[:0]=[str(src/'test'),str(src/'src'),str(root/'embit-eb6104fd85d3becabba628756cd5e1b75619f3a1'/'src')]
    sys.modules.pop('platform',None)
    from native_support import setup_native_stubs
    setup_native_stubs()
    from tests.util import get_keystore,get_wallets_app
    from embit.psbt import PSBT
    import embit.util.secp256k1 as secp
    data=json.loads(sys.stdin.readline())
    ks=get_keystore(data['disposable'])
    assert ks.fingerprint.hex().lower()==data['fp'].lower()
    m=get_wallets_app(ks,'main').manager
    print(json.dumps({'ready':True,'backend':secp.ec_pubkey_create.__module__}),flush=True)
    for line in sys.stdin:
        data=json.loads(line)
        raw=base64.b64decode(data['request'],validate=True)
        assert (PSBT.parse(raw).version or 0)==data['v']
        filled=io.BytesIO()
        owned,meta=m.preprocess_psbt(io.BytesIO(raw),filled)
        assert len(owned)==1 and None not in owned and not meta.get('warnings')
        assert meta['fee']==data['fee'] and len(meta['outputs'])==len(data['outputs'])
        for row,expected in zip(meta['outputs'],data['outputs']):
            assert row['address']==expected['address'] and row['value']==int(expected['amountSats'])
            assert row['change']==(expected['role']=='Change')
            if expected['role']=='Self-transfer':assert row.get('label') and 'change' not in row['label'].lower()
        filled.seek(0)
        view=m.PSBTViewClass.view(filled,compress=True)
        out=io.BytesIO()
        m.sign_psbtview(view,out,owned,None)
        assert all(len(i.partial_sigs)==1 for i in PSBT.parse(out.getvalue()).inputs)
        print(json.dumps({'reply':base64.b64encode(out.getvalue()).decode()}),flush=True)
if sys.argv[1:]==['--worker']:
    vendor()
    sys.exit(0)
from playwright.sync_api import sync_playwright
cli=argparse.ArgumentParser()
cli.add_argument('html',type=Path)
cli.add_argument('sha256')
cli.add_argument('--archives',type=Path,required=True)
cli.add_argument('--chromium',required=True)
args=cli.parse_args()
assert sha(args.html)==args.sha256
def call(expr,arg=None):
    return p.evaluate("""(arg)=>{const a=document.querySelector('[x-data=app]')._x_dataStack[0];"""+expr+'}',arg)
def release_previous():
    # The preceding test used a disposable response; exercise the real replacement guard.
    if not call("return a.isTestComplete"):return
    prior=call("return a.testNumber")
    assert call("return a.hasUnsavedResponseWork && a.randomizeTransaction('small') && a.transactionChangePending")
    p.locator('#response-replacement #confirm-new-transaction').click()
    assert call("return !a.transactionChangePending && a.testNumber===arg+1 && !a.isTestComplete",prior)
def compare_and_return():
    request=call("return a.screenReview.requestSha256")
    assert request and call("return a.signStage==='transfer' && a.reviewRequired && !a.screenReady")
    p.locator('.transfer-footer button.confirmation-primary').click()
    assert call("return a.signStage==='compare' && a.outputsOpen && a.screenReview.requestSha256===arg",request)
    p.locator('#output-review').wait_for(state='visible')
    p.locator('#screen-check .signer-confirmation button.confirmation-primary').click()
    assert call("return a.signStage==='return' && a.screenReady && a.screenReview.requestSha256===arg && a.screenReview.observation==='confirmed'",request)
def ask(data):
    proc.stdin.write(json.dumps(data)+'\n')
    proc.stdin.flush()
    reply=proc.stdout.readline()
    if not reply:raise RuntimeError('Specter worker did not complete')
    return json.loads(reply)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
    for name,pin in pins.items():
        file=args.archives/(name+'.tar.gz')
        assert sha(file)==pin
        with tarfile.open(file) as package:
            for item in package:
                if item.isfile() and (item.name.endswith('.py') or (name=='embit' and '/src/' in item.name)):
                    package.extract(item,tmp,filter='data')
    b=pw.chromium.launch(executable_path=args.chromium,args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer'])
    p=b.new_page(viewport=dict(width=320,height=760),offline=True)
    errors=[]
    p.on('pageerror',lambda e: errors.append(type(e).__name__))
    p.goto(args.html.resolve().as_uri(),timeout=35000)
    p.wait_for_function('document.documentElement.dataset.appReady==="true"')
    p.click('#start-safe-test')
    p.click('#wallet-loaded')
    call("a.device='Specter DIY';a.firmware='1.10.5'")
    with subprocess.Popen([sys.executable,'-IB',str(Path(__file__).resolve()),'--worker'],
        cwd=tmp,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        state=ask(call('return {disposable:a.seed.value,fp:a.walletFingerprint}'))
        assert state['ready']
        print(json.dumps(dict(htmlSHA256=args.sha256,archives=pins,browser=b.version,hardware=False,display=False,simulatedConfirmation=True,**state)),flush=True)
        results=[]
        for v in (0,2):
            for case in ('change','self','inputs'):
                release_previous()
                call("""a.psbtVersion=String(arg[0]);a.startScreenCase(arg[1])""",[v,case])
                assert call("return a.screenReview.scope==='manual-checklist' && a.reviewRequired")
                data=call("""return {request:a.psbtBase64,outputs:a.outputReview.outputs,fee:Number(a.reviewSummary.feeSats),
                    v:Number(a.psbtVersion),inputs:a.inputs.length}""")
                assert data['v']==v and data['fee']==300 and data['inputs']==(2 if case=='inputs' else 1)
                assert [o['role'] for o in data['outputs']]==(['Self-transfer'] if case=='self' else ['Recipient','Change'])
                reply=base64.b64decode(ask(data)['reply'],validate=True)
                compare_and_return()
                p.locator('input[type=file]').first.set_input_files(dict(name='return.psbt',mimeType='application/octet-stream',buffer=reply))
                p.wait_for_function("""()=>document.querySelector('[x-data=app]')._x_dataStack[0].step===3""",timeout=12000)
                row=call("""return {verified:a.analysis?.evidence?.signaturesVerified,method:a.report().submissionMethod,
                result:a.resultState,state:a.resultDisplayState,meta:a.metadataSummary?.status,returned:a.metadataSummary?.returnedVersion,
                observation:a.report().screenReview.observation,changes:a.analysis?.metadata?.fields?.filter(x=>x.classification==='unexpected').map(x=>[x.scope,x.type,x.change])}""")
                row.update(version=v,case=case)
                print(json.dumps(row),flush=True)
                assert row['verified']==data['inputs'] and row['result']=='match' and row['observation']=='confirmed' and row['method']=='file'
                assert row['state']==('review' if row['meta']=='unexpected' else 'match')
                assert row['state']=='review' and row['meta']=='unexpected' and row['returned']==v
                expected=[['input',6,'removed']]*data['inputs']+[['output',2,'removed']]
                assert sorted(row['changes'])==sorted(expected)
                results.append(row)
        proc.stdin.close()
        assert proc.wait(timeout=10)==0 and not errors
    b.close()
    assert sha(args.html)==args.sha256
    print(json.dumps(dict(complete=True,matched=len(results),review=sum(x['state']=='review' for x in results),verifiedInputs=sum(x['verified'] for x in results))),flush=True)
