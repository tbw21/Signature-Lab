"""Software interoperability with pinned 0.8.8 sources and disposable requests only."""
import argparse,tarfile,tempfile
if not __debug__: raise RuntimeError("Enable Python assertions")
from pathlib import Path
import sys,types,json,base64,hashlib,time,io,ctypes as ct,traceback,re
from PIL import Image
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser()
parser.add_argument("html",type=Path)
parser.add_argument("sha256")
parser.add_argument("--chromium",required=True)
parser.add_argument("--archives",required=True,type=Path)
args=parser.parse_args()
rc=args.html.resolve()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(rc)==args.sha256
hashes={"tag":"40a64bac6aa3a2e9f0837d7b353a4bfe2a8d6ef700aea1452f69f2b54c3f6187",
        "embit":"8bf4b10073c67400370ce523fb16f035fe759f6fdd987c579bdcc268d75ed770",
        "urtypes":"bab06f952d9c93c8756068e2252751840b3c7ba102cdb273c4325c57e991bd2e"}
tmp=tempfile.TemporaryDirectory()
d=Path(tmp.name)
for name,expected in hashes.items():
 archive=args.archives/(name+'.tgz')
 assert sha(archive)==expected
 with tarfile.open(archive) as src_archive:
  for item in src_archive:
   if item.isfile() and '/src/' in item.name:
    src_archive.extract(item,d,filter='data')
src=d/'seedsigner-0.8.8'/'src'
sys.path[:0]=[str(src.resolve()),str((d/'embit-0.8.0'/'src').resolve()),str(next(d.glob('urtypes-*/src')).resolve())]
from seedsigner.models import settings_definition
sys.modules['seedsigner.models.settings']=settings_definition
# Camera bindings and image rendering are unused. Only the encoder's text is passed to the browser.
stub=types.ModuleType('pyzbar');stub.pyzbar=stub;stub.ZBarSymbol=object
sys.modules['pyzbar']=sys.modules['pyzbar.pyzbar']=stub
blank=types.ModuleType('seedsigner.helpers.qr');blank.QR=object
sys.modules['seedsigner.helpers.qr']=blank
from seedsigner.models.seed import Seed
from seedsigner.models.psbt_parser import PSBTParser
from seedsigner.models.decode_qr import DecodeQR
from seedsigner.models.encode_qr import UrPsbtQrEncoder
from embit.util import secp256k1
assert secp256k1.ec_pubkey_create.__module__.endswith('ctypes_secp256k1')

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
def test_version(sc,v,trans):
 result={'scenario':sc,'version':v,'transport':trans}
 try:
  release_previous()
  call('a.psbtVersion=String(arg[1]);a.randomizeTransaction(arg[0]);a.setPsbtQrMode(arg[2]);a.recompute()',[sc,v,trans])
  p.wait_for_function('()=>('+app+').transactionReady && ('+app+').psbtQrAvailable',timeout=16000)
  data=call('return {b64:a.psbtBase64,caption:a.psbtQrCaption,inCount:a.inputs.length,number:a.testNumber,fee:String(a.reviewSummary.feeSats),to:String(a.reviewSummary.paymentSats),change:String(a.reviewSummary.returnSats)}')
  result.update(n=data['inCount'],id=data['number'])
  parts=int(re.search(r'(\d+) frame',data['caption'])[1])
  result.update(parts=parts)
  assert ('BBQr' if trans=='bbqr' else 'BC-UR') in data['caption']
  dec=DecodeQR();seen=set()
  until=time.monotonic()+max(13,parts*1.35)
  while len(seen)<parts and time.monotonic()<until:
   val=call("return a.$refs.psbtQrCanvas.toDataURL('image/png')")
   if val not in seen:
    dec.add_data(read_png(val));seen.add(val)
   p.wait_for_timeout(72)
  result['decoded']=len(seen)
  assert dec.is_complete and dec.get_data_psbt()==base64.b64decode(data['b64'])
  psbt=dec.get_psbt();assert psbt is not None
  assert (psbt.version or 0)==v
  seed=Seed(call("return a.seed.value.split(' ')"))
  parsed=PSBTParser(psbt,seed)
  result.update(warnings=parsed.warnings,amounts=parsed.fee_amount==int(data['fee']) and parsed.change_amount==int(data['change']) and parsed.spend_amount==int(data['to']))
  assert parsed.warnings==call("return a.screenReview.expected")
  compare_and_return()
  count=psbt.sign_with(parsed.root);assert count==data['inCount']
  trimmed=PSBTParser.trim(psbt)
  enc=UrPsbtQrEncoder(psbt=trimmed)
  back=[enc.next_part() for j in range(enc.seq_len())]
  result['returnParts']=len(back)
  call("a.acceptArtifact(arg)",'\n'.join(back))
  res=call("return {state:a.resultDisplayState,meta:a.metadataSummary?.status,returned:a.metadataSummary?.returnedVersion,sigs:a.analysis?.evidence?.signaturesVerified,method:a.analysis?.matched?.ids,err:a.parseProblem||a.analysis?.error||''}")
  assert call("return a.report().screenReview.observation")=="confirmed"
  assert res["meta"]=="expected" and res["returned"]==0 and not res["err"]
  result.update(res);result['ok']=bool(res['state']=='match' and res.get('sigs')==data['inCount'] and 'grind-embit' in res.get('method',[]) and result['amounts'])
 except Exception as e:
  result.update(ok=False,issue=type(e).__name__,line=traceback.extract_tb(e.__traceback__)[-1].lineno)
 print(json.dumps(result),flush=True);return result
if __name__=='__main__':
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=args.chromium,args=['--no-sandbox','--disable-gpu','--disable-software-rasterizer'],timeout=16000)
  p=b.new_page(viewport={'width':320,'height':650},offline=True);p.set_default_timeout(12000)
  errors=[]
  p.on('pageerror',lambda e:errors.append(type(e).__name__))
  print(json.dumps(dict(htmlSHA256=args.sha256,backend=secp256k1.ec_pubkey_create.__module__,browser=b.version,archives=hashes,hardware=False,simulatedConfirmation=True)),flush=True)
  p.goto(rc.resolve().as_uri(),timeout=30000)
  p.wait_for_function('document.documentElement.dataset.appReady==="true"')
  p.locator('#start-safe-test').click();p.locator('#wallet-loaded').click()
  call("a.device='SeedSigner';a.firmware='0.8.8'")
  seed=Seed(call("return a.seed.value.split(' ')"))
  for case in ('change','self','inputs','below','at','above','krux','nearIndex','farIndex'):
   call("a.startScreenCase(arg)",case)
   assert call("return a.signStage==='transfer' && a.reviewRequired && a.showTransactionQr")
   psbt=DecodeQR();psbt.add_data(call('return a.psbtBase64').encode())
   parsed=PSBTParser(psbt.get_psbt(),seed)
   plan=call("return a.screenReview")
   assert parsed.warnings==plan['expected'],(case,parsed.warnings,plan['expected'])
   assert parsed.fee_amount==int(plan["feeSats"]) and parsed.get_total_output_value()==int(plan['spendSats'])
   assert parsed.change_amount==int(plan["changeSats"])+int(plan["selfTransferSats"])
   assert parsed.is_high_fee==(case=="above")
   assert ("change_address_index_beyond_window" in parsed.warnings)==(case=="farIndex")
   print(json.dumps(dict(case=case,fee=parsed.fee_amount,warnings=parsed.warnings,matched=True)),flush=True)
  results=[]
  for sc in ('small','medium','large','batch','consolidation','boundary'):
   for v in (0,2):
    for trans in ('ur','bbqr'):
     r=test_version(sc,v,trans);results.append(r)
     if not r['ok']:raise RuntimeError('Software comparison failed')
  b.close()
  assert len(results)==24 and not errors and sha(rc)==args.sha256
  print(json.dumps(dict(complete=True,roundtrips=len(results),checks=9,verifiedInputs=sum(x['sigs'] for x in results))),flush=True)
