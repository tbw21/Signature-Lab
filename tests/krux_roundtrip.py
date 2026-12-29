"""Krux v26.11.0 positive interoperability harness. Run in an isolated process."""
import importlib.util
import argparse, base64, ctypes as ct, hashlib, io, json, os, random, re, sys, tarfile, tempfile, time, types, zlib
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Tests require active assertions")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("html", type=Path)
parser.add_argument("sha256")
parser.add_argument("--archives", type=Path, default=Path(__file__).parent)
parser.add_argument("--chromium", default=os.environ.get("CHROMIUM_PATH","/usr/bin/chromium"))
parser.add_argument("--profile",action="store_true",help="Compare the app Krux 26.11.0 expectations with real Krux warning text and simulate user confirmation")
args = parser.parse_args()
sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(args.html)==args.sha256, "candidate identity"
krux="659df8d38f2a1f92ca1f96180a818659a2e90240"
embit="28cc84f0b882bc8ab8b4aabf10725ce1588a6451"
hashes={"krux":"f4f684778dc680a4e60ebe167886cf2f5cba170ac82fa38a5514020cfa8810f8",
        "embit":"f7c5d34fdb94bb304d72ae71112980fa33ba4b1a58f4e09705046e81e82ffaef"}
tmp=tempfile.TemporaryDirectory()
for name, prefix in [("krux","krux-26.11.0"), ("embit","embit-"+embit)]:
    path=args.archives/(name+".tar.gz")
    assert sha(path)==hashes[name], "dependency mismatch"
    src=Path(tmp.name)/prefix/"src"
    with tarfile.open(path) as archive:
        archive.extractall(tmp.name, members=[m for m in archive if m.isfile() and m.name.startswith(prefix+"/src/"+name+"/") and m.name.endswith(".py")],filter="data")
    sys.path.insert(0,str(src))
# Platform shims only. Leave Krux and embit file bytes intact.
def module(name,**items):
    obj=types.ModuleType(name)
    vars(obj).update(items)
    sys.modules[name]=obj
class RawDeflate:
    def __init__(self,stream): self.stream=stream
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def read(self): return zlib.decompress(self.stream.getvalue(),wbits=-15)
    def write(self,data): self.stream.write(zlib.compress(data,wbits=-15))
module("deflate",DeflateIO=RawDeflate)
module("base32",encode=lambda b,_:base64.b32encode(b).decode().rstrip("="),decode=base64.b32decode)
module("uUR",UR=type("UR",(),{}),Types=None) # Not exercised
module("qrcode",encode=lambda part:part)  # Return the frame text before device rendering
module("krux.krux_settings",Settings=lambda:types.SimpleNamespace(i18n=types.SimpleNamespace(locale='en-US')),DEFAULT_LOCALE='en-US',t=lambda s:s)
network_name = "test"
module("krux.settings",**{network_name.upper()+"_TXT":network_name},THIN_SPACE="\u2009",ELLIPSIS="…")
sys.modules["urandom"]=random
from krux.key import Key,TYPE_SINGLESIG,NETWORKS
from krux.wallet import Wallet
from krux.qr import QRPartParser, FORMAT_BBQR,to_qr_codes
from krux.psbt import PSBTSigner
from krux.format import format_btc,format_address
from embit.util import secp256k1
for cls in (Wallet,Key,PSBTSigner,QRPartParser):
    assert Path(sys.modules[cls.__module__].__file__).is_relative_to(tmp.name)
assert Path(secp256k1.__file__).is_relative_to(tmp.name)
# Call the unmodified three Home warning methods. No actual display, device,
# camera or button. Record display text, and never approve through the prompt.
module("krux.pages",Page=object,Menu=None,MENU_CONTINUE=None,ESC_KEY=None,LOAD_FROM_CAMERA=None,LOAD_FROM_SD=None)
module("krux.display",BOTTOM_PROMPT_LINE=0)
module("krux.kboard",kboard=None)
spec=importlib.util.spec_from_file_location("home",Path(tmp.name)/"krux-26.11.0/src/krux/pages/home_pages/home.py")
home=importlib.util.module_from_spec(spec)
spec.loader.exec_module(home)
def warnings(signer,fee_percent):
    text=[]
    screen=types.SimpleNamespace(clear=lambda:None,draw_centered_text=lambda msg,**kwargs:text.append(msg))
    ui=types.SimpleNamespace(ctx=types.SimpleNamespace(display=screen),prompt=lambda *args:False)
    home.Home._unverified_amounts_psbt_warn(ui,signer)
    home.Home._distant_index_psbt_warn(ui,signer)
    home.Home._fees_psbt_warn(ui,fee_percent)
    codes={"Unverified input amounts!":"unverified_inputs","Distant address!":"distant_address","High fees!":"high_fee"}
    result=[]
    for msg in text:
        found=[c for k,c in codes.items() if k in msg]
        assert len(found)==1
        result.extend(found)
    return result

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
def call(stmt,arg=None): return p.evaluate('(arg)=>{const a='+app+';'+stmt+'}',arg)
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
def one(v,n,fee,index):
    # Disposable test wallet and synthetic transaction references from Signature Lab.
    release_previous()
    call("""a.psbtVersion=String(arg[0]);a.randomizeTransaction('medium');
    const one=a.inputs[0]; a.inputs=[one];
    if(arg[1]===2) {
      const row=JSON.parse(JSON.stringify(one));row.id=444444;row.utxoId.value=one.utxoId.value.split(':')[0]+':17';
      row.amount.value='15000';row.pathSuffix.value='0h/0/18';a.inputs.push(row)
    }
    one.pathSuffix.value='0h/0/17';one.amount.value=String(30000+arg[2]-(arg[1]===2?15000:0));
    const out=a.outputs.find(x=>!x.dest.value.startsWith('m/'));
    const ch=JSON.parse(JSON.stringify(out));ch.id=555555;ch.amount.value='20000';ch.dest.value='m/84h/0h/0h/1/'+arg[3];
    out.amount.value='10000';a.outputs=[out,ch];a.recompute();a.setPsbtQrMode('bbqr')""",[v,n,fee,index])
    p.wait_for_function('()=>('+app+').transactionReady && ('+app+').psbtQrAvailable',timeout=16000)
    data=call("""return {request:a.psbtBase64,caption:a.psbtQrCaption,fee:String(a.reviewSummary.feeSats),
        outputs:a.outputReview.outputs.map(x=>[x.role,x.address,Number(x.amountSats)])}""")
    assert data["fee"]==str(fee) and "BBQr" in data["caption"]
    assert [(role,value) for role,_,value in data["outputs"]]==[('Recipient',10000),('Change',20000)]
    dec=QRPartParser()
    until=time.monotonic()+15
    while not dec.is_complete() and time.monotonic()<until:
        frame=read_png(call("return a.$refs.psbtQrCanvas.toDataURL('image/png')")).decode()
        dec.parse(frame)
        p.wait_for_timeout(65)
    assert dec.is_complete() and dec.format==FORMAT_BBQR
    request=dec.result()
    assert request==base64.b64decode(data["request"])
    signer=PSBTSigner(wallet,request,FORMAT_BBQR)
    assert not signer.path_mismatch() and (signer.psbt.version or 0)==v
    outputs,fee_percent=signer.outputs()
    assert signer.unverified_input_amounts()==(n>1)
    assert fee_percent=={300:3.0,1000:10.0,1001:10.1}[fee]
    assert signer.distant_paths==(["1/1018"] if index==1018 else [])
    expected=warnings(signer,fee_percent)
    assert expected=={300:[],1000:["high_fee"],1001:["unverified_inputs","distant_address","high_fee"]}[fee]
    if args.profile:
        observed=call("return a.screenReview.expected")
        assert observed==expected, (observed,expected)
    compare_and_return()
    assert signer.psbt.fee()==fee
    assert len(outputs)==3
    for (_,address,amount),title,msg in zip(data["outputs"],["Spend:","Change:"],outputs[1:]):
        assert title in msg and format_address(address) in msg and format_btc(amount) in msg
    signer.sign()
    assert len(signer.psbt.inputs)==n and all(len(x.partial_sigs)==1 for x in signer.psbt.inputs)
    code,fmt=signer.psbt_qr()
    assert fmt==FORMAT_BBQR
    enc=to_qr_codes(code,65,fmt)
    first,count=next(enc)
    reply=[first]+[next(enc)[0] for _ in range(count-1)]
    call("a.acceptArtifact(arg)",'\n'.join(reply))
    check=call("""return {result:a.resultState,state:a.resultDisplayState,meta:a.metadataSummary?.status,returned:a.metadataSummary?.returnedVersion,
      verified:a.analysis?.evidence?.signaturesVerified,methods:a.analysis?.matched?.ids,
      changes:a.analysis?.metadata?.fields?.filter(x=>x.classification==='unexpected').map(x=>[x.scope,x.type,x.change])}""")
    assert call("return a.report().screenReview.observation")=="confirmed"
    print(json.dumps(dict(warnings=expected,simulatedConfirmation=True,profileChecked=args.profile,version=v,inputs=n,feeSats=fee,feePercent=fee_percent,unverifiedInputs=(n>1),requestFrames=dec.total_count(),returnFrames=count,**check)),flush=True)
    assert check["result"]=="match" and check["verified"]==n and check["returned"]==v
    assert "grind-embit" in check["methods"]
    assert check["state"]=="review" and check["meta"]=="unexpected"
    changes=([["global",6,"added"]] if v==2 else [])+[["input",6,"removed"]]*n+[["output",2,"removed"]]
    assert sorted(check["changes"])==sorted(changes)
    return check
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=args.chromium,args=["--no-sandbox","--disable-gpu","--disable-software-rasterizer"],timeout=30000)
    p=b.new_page(viewport={"width":320,"height":710},offline=True)
    errors=[]
    p.on("pageerror",lambda e:errors.append(type(e).__name__))
    p.set_default_timeout(15000)
    p.goto(args.html.resolve().as_uri(),timeout=30000)
    p.wait_for_function('document.documentElement.dataset.appReady==="true"')
    p.locator('#start-safe-test').click()
    key=Key(call("return a.seed.value"),TYPE_SINGLESIG,NETWORKS["main"])
    assert key.fingerprint.hex().lower()==call("return a.walletFingerprint").lower()
    wallet=Wallet(key)
    if args.profile: call("a.device='Krux';a.firmware='26.11.0'")
    p.locator('#wallet-loaded').click()
    print(json.dumps(dict(htmlSHA256=args.sha256,krux=krux,embit=embit,backend=secp256k1.ec_pubkey_create.__module__,browser=b.version,archives=hashes,hardware=False,display=False)),flush=True)
    runs=[one(v,n,fee,index) for v in (0,2) for n,fee,index in [(1,300,19),(1,1000,19),(2,1001,1018)]]
    assert not errors and sha(args.html)==args.sha256
    b.close()
    print(json.dumps(dict(complete=True,matched=len(runs),review=sum(x["state"]=="review" for x in runs),verifiedInputs=sum(x["verified"] for x in runs))))
