"""Read-only PSBT import and BBQr transport test on unmodified shared source.
Use only Lab-generated examples. No hardware UI, approval, validation or signing.
"""
import base64,io,sys,json,types,hashlib,struct,binascii,os,zlib,subprocess,argparse
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions required')
pins={'bbqr':'1b18427539a7d4e79574d30a30f92c7f18e3f94982a04f608c6483cfbe462b42',
'psbt':'72b35f87e47145df86137d473a2645a02b1c5f69d187ade732aa241d93b107cd',
'opcodes':'963ccce6251e65e78b1b6e1e9d708912156cb8285d2667379c7500e276c2a1a7',
'serializations':'51bce3c5b2fdd95eae38b73c0f2ad8740484dbd673548c91bee7bab729d4cb46',
'constants':'2020f93dd3f6636539794264ca6a14e9abaa814d1c73d59b1a40420207a6904f'}
def worker():
    from types import SimpleNamespace as NS
    def unused(*args,**kwargs):raise RuntimeError('Not a reader operation')
    def module(name,**kwargs):
        m=sys.modules[name]=types.ModuleType(name)
        vars(m).update(kwargs)
        return m
    def load(name,file):
        path=cache/(file+'.py')
        source=path.read_bytes()
        assert hashlib.sha256(source).hexdigest()==pins[file.split('-')[-1]]
        m=module(name,const=lambda x:x,memoryview=lambda x:memoryview(x.encode() if isinstance(x,str) else x))
        exec(compile(source,str(path),'exec'),vars(m))
        return m
    cache=Path(sys.argv[2])
    for name in ['utime','stash','history','ckcc']:module(name)
    module('ckcc',is_simulator=lambda:False)
    module('chains',NLOCK_IS_TIME=500000000)
    module('multisig',MultisigWallet=unused,disassemble_multisig_mn=unused)
    module('sffile',SizerFile=unused)
    module('wif',WIFStore=object)
    module('glob',settings={},dis=NS(draw_bbqr_progress=lambda *a,**k:None))
    module('version',MAX_TXN_LEN=384*1024)
    module('utils',**{k:unused for k in ('xfp2str','B2A','keypath_to_str','seconds2human_readable','datetime_from_timestamp','datetime_to_str','node_from_privkey','problem_file_line')})
    module('exceptions',QRDecodeExplained=ValueError,FatalPSBTIssue=RuntimeError,FraudulentChangeOutput=RuntimeError)
    module('ngu',hash=NS(sha256s=unused,sha256d=unused,ripemd160=unused,hash160=unused),
           codecs=NS(b32_encode=base64.b32encode,b32_decode=lambda b:base64.b32decode(b+b'='*((-len(b))%8))))
    sys.modules.update(ubinascii=binascii,uzlib=zlib,ustruct=struct,uio=io,uhashlib=hashlib)
    load('public_constants','constants')
    for prefix in ['mk-','q-']:
        for name in ('opcodes','serializations','psbt','bbqr'):
            source=prefix+name
            if hashlib.sha256((cache/(source+'.py')).read_bytes()).hexdigest()!=pins[name]:raise ValueError('Pinned source differs')
    load('opcodes','mk-opcodes')
    load('serializations','mk-serializations')
    psbt=load('psbt','mk-psbt')
    qr=load('bbqr','q-bbqr')
    for line in sys.stdin:
        data=json.loads(line)
        raw=base64.b64decode(data['request'],validate=True)
        if data['frames']:
            storage=qr.BBQrStorage()
            parts=qr.BBQrState(storage)
            for frame in data['frames']:parts.collect(frame)
            assert parts.is_complete()
            kind,size,decoded=storage.finalize()
            assert kind=='P' and size==len(raw) and decoded[:size]==raw
        req=psbt.psbtObject.read_psbt(io.BytesIO(raw))
        assert req.num_inputs==data['inputs'] and req.num_outputs==len(data['outputs'])
        assert (req.version or 0)==data['v'] and req.lock_time==data['lock']
        # The full async device validation flow is out of scope. Use the already parsed version to select the iterator.
        req.is_v2=(req.version==2)
        assert [(out.nValue,out.scriptPubKey.hex()) for _,out in req.output_iter()]==[(int(x['amountSats']),x['scriptHex']) for x in data['outputs']]
        print(json.dumps({'read':True,'version':data['v'],'inputs':req.num_inputs,'outputs':req.num_outputs,'locktime':req.lock_time,'frames':len(data['frames'])}),flush=True)
if sys.argv[1:2]==['--worker']:
    worker()
    sys.exit(0)
import time,ctypes as ct,re
from PIL import Image
from playwright.sync_api import sync_playwright
cli=argparse.ArgumentParser()
cli.add_argument('html',type=Path)
cli.add_argument('sha256')
cli.add_argument('--archives',type=Path,required=True)
cli.add_argument('--chromium',required=True)
args=cli.parse_args()
assert hashlib.sha256(args.html.read_bytes()).hexdigest()==args.sha256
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
app="document.querySelector('[x-data=app]')._x_dataStack[0]"
def call(stmt,arg=None):return p.evaluate('(arg)=>{const a='+app+';'+stmt+'}',arg)
with sync_playwright() as pw,subprocess.Popen([sys.executable,'-IB',str(Path(__file__).resolve()),'--worker',str(args.archives.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
    b=pw.chromium.launch(executable_path=args.chromium,args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer'])
    p=b.new_page(viewport=dict(width=320,height=760),offline=True)
    errors=[]
    p.on('pageerror',lambda e: errors.append(type(e).__name__))
    p.goto(args.html.resolve().as_uri(),timeout=35000)
    p.wait_for_function('document.documentElement.dataset.appReady==="true"')
    p.click('#start-safe-test')
    p.click('#wallet-loaded')
    call("a.device='COLDCARD Q';a.firmware='1.5.3Q'")
    print(json.dumps(dict(htmlSHA256=args.sha256,browser=b.version,hardware=False,signing=False,sharedReader=True,pins=pins)),flush=True)
    count=0
    for v in (0,2):
        for case in ('change','self','inputs'):
            call("""a.psbtVersion=String(arg[0]);a.startScreenCase(arg[1]);a.setPsbtQrMode('bbqr')""",[v,case])
            if case=='inputs': call("a.invalidate();a.lockTime.value='852864';a.recompute()")
            assert call("return a.signStage==='transfer' && a.showTransactionQr")
            assert call("return a.screenReview.scope==='manual-checklist' && a.reviewRequired && a.psbtQrAvailable")
            p.wait_for_timeout(300)
            data=call("""return {request:a.psbtBase64,outputs:a.outputReview.outputs,lock:Number(a.lockTime.value),
                v:Number(a.psbtVersion),inputs:a.inputs.length,caption:a.psbtQrCaption}""")
            assert data['v']==v and data['inputs']==(2 if case=='inputs' else 1)
            parts=int(re.search(r'(\d+) frame',data['caption'])[1])
            assert 'BBQr' in data['caption']
            frames={}
            until=time.monotonic()+max(13,parts*1.35)
            while len(frames)<parts and time.monotonic()<until:
                current=call("return a.$refs.psbtQrCanvas.toDataURL('image/png')")
                if current not in frames:frames[current]=read_png(current).decode('ascii')
                p.wait_for_timeout(72)
            assert len(frames)==parts
            data['frames']=list(frames.values())
            proc.stdin.write(json.dumps(data)+'\n')
            proc.stdin.flush()
            resp=json.loads(proc.stdout.readline())
            assert resp['read'] and resp['frames']==parts
            print(json.dumps(dict(case=case,encoding=data['frames'][0][2],**resp)),flush=True)
            count+=1
    proc.stdin.close()
    assert proc.wait(timeout=10)==0 and not errors and count==6
    assert hashlib.sha256(args.html.read_bytes()).hexdigest()==args.sha256
    b.close()
    print(json.dumps(dict(complete=True,requests=count,signaturesTested=0)),flush=True)
