#!/usr/bin/env python3
"""Protocol regression tests using an isolated instrumented copy of the built RC43.1 app."""
from pathlib import Path
import re,hashlib,base64,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'test-artifacts';OUT.mkdir(exist_ok=True)
text=(ROOT/'dist'/'Signature-Lab-RC43.1.html').read_text()
exports="""globalThis.__audit=Object.freeze({ap,K,Ra,up,wp,Tp,Np,zp,Fp,Pv,E_,tbwBBQrCodec,w_,tbwPsbtMaps,tbwAssessMetadata,jv,bm});sa.start();"""
assert text.count('sa.start();')==1
text=text.replace('sa.start();',exports)
match=re.search(r'<script type="module" crossorigin>([\s\S]*?)</script>',text)
sha=base64.b64encode(hashlib.sha256(match.group(1).encode()).digest()).decode()
text=re.sub(r"script-src 'sha256-[^']+'",'script-src \'sha256-'+sha+"'",text,count=1)
instrumented=OUT/'instrumented-for-tests.html';instrumented.write_text(text)

CHECKS=r"""async()=>{
 const A=__audit,a=document.querySelector('[x-data=app]')._x_dataStack[0],out=[];
 const rawOpts={allowUnknownOutputs:true,allowUnknownInputs:true,disableScriptCheck:true};
 async function run(version){
  a.landingDismissed=true;a.acknowledged=true;a.psbtVersion=String(version);a.signingPolicy='compatible';a.invalidate();a.recompute({explicit:true});
  const spec=a.buildSpec().spec,root=A.up(spec.mnemonic),refs=A.Np(spec,root),ref=refs[0],tx=A.ap.fromRaw(A.K.decode(ref.txHex),rawOpts);
  const prepare=mode=>{const p=A.wp(spec,root);for(let i=0;i<spec.inputs.length;i++){const w=tx.getInput(i).finalScriptWitness;p.updateInput(i,mode==='final'?{finalScriptWitness:w}:{partialSig:[[w[1],w[0]]]},true);}return p;};
  const assess=(bytes,label)=>{try{const r=A.zp(spec,{kind:'psbt',bytes},refs,root,A.K.encode(A.Tp(spec,root)));out.push({version,label,accepted:r.ok,match:!!r.matched,error:r.error||null,metadata:r.metadata?.status,unexpected:r.metadata?.unexpected,reduced:r.metadata?.reducedResponse});return r;}catch(e){out.push({version,label,thrown:String(e)});}};
  const final=prepare('final');assess(final.toPSBT(version),'final-same-version');assess(prepare('partial').toPSBT(version),'partial-same-version');assess(final.toPSBT(version===0?2:0),'converted-version');
  const invalid=Uint8Array.from(final.toPSBT(version));invalid[invalid.length-1]^=1;assess(invalid,'mutated-last-byte');
  const proprietary=prepare('final');proprietary.global.proprietary=[[Uint8Array.of(4,1,2,3,4),Uint8Array.of(5,6,7)]];assess(proprietary.toPSBT(version),'unexpected-global-proprietary');
  const reduced=A.ap.fromPSBT(final.toPSBT(version),{...rawOpts,allowUnknown:true});for(const input of reduced.inputs){delete input.witnessUtxo;delete input.bip32Derivation;delete input.nonWitnessUtxo;}for(const output of reduced.outputs)delete output.bip32Derivation;assess(reduced.toPSBT(version),'reduced-signature-only');
  // Deterministic, non-exhaustive mutation smoke: the verifier must fail closed or report an
  // exact match/review; it must not throw an uncaught parser exception or accept a false match.
  let state=0x52f3a1+version, mutations=0;
  const random=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state;};
  const valid=final.toPSBT(version);
  for(let index=0;index<64;index++){
   const changed=Uint8Array.from(valid),position=5+(random()%(changed.length-5));changed[position]^=1+(random()&255);
   try{const result=A.zp(spec,{kind:'psbt',bytes:changed},refs,root,A.K.encode(A.Tp(spec,root)));
    if(result.ok&&!result.matched)throw new Error('Mutation accepted without a reference match');
    mutations++;}
   catch(error){out.push({version,label:'uncaught-mutation-exception',position,error:String(error)});return;}
  }
  out.push({version,label:'deterministic-mutation-smoke',acceptedMutationsHandled:mutations});
 }
 for(const version of [0,2])await run(version);
 const spec=a.buildSpec().spec,psbt=A.Tp(spec,A.up(spec.mnemonic));
 for(const family of ['bbqr','ur']){
  let frames;if(family==='bbqr'){const plan=A.tbwBBQrCodec().plan(psbt,'P');frames=plan.frames.slice().reverse();}else{frames=A.w_(psbt);if(frames.length>1)frames=[...frames.slice(1),frames[0]];}
  const session=new A.E_();for(const frame of frames)session.feed(frame);const decoded=session.verify();
  out.push({family,accepted:A.K.encode(decoded.bytes)===A.K.encode(psbt),frames:frames.length});
 }
 for(const [family,text] of [['bbqr',A.tbwBBQrCodec().plan(psbt,'P').frames.slice(0,-1).join('\n')],['ur',A.w_(psbt).slice(0,-1).join(' ')],['specter','p1of2 '+A.Ra.encode(psbt).slice(0,20)]]){
  try{A.Pv(text);out.push({family:'incomplete-'+family,rejected:false});}catch(e){out.push({family:'incomplete-'+family,rejected:true,code:e.code});}
 }
 return out;
}"""
with sync_playwright() as p:
 b=p.chromium.launch(headless=True);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(instrumented.as_uri());page.wait_for_function("document.documentElement.dataset.appReady==='true'")
 result=page.evaluate(CHECKS)
 metadata_keys={'final-same-version','partial-same-version','converted-version','unexpected-global-proprietary','reduced-signature-only'}
 for row in result:
  label=row.get('label','')
  if label in metadata_keys:
   assert row.get('accepted') and row.get('match'),row
   if label=='unexpected-global-proprietary':assert row['metadata']=='unexpected' and row['unexpected']==1,row
   if label=='reduced-signature-only':assert row['reduced'],row
   if label!='unexpected-global-proprietary':assert row['unexpected']==0,row
  if label=='mutated-last-byte':assert not row.get('accepted'),row
  if label=='deterministic-mutation-smoke':assert row['acceptedMutationsHandled']==64,row
  if 'thrown' in row or label=='uncaught-mutation-exception':raise AssertionError(row)
 for row in result:
  if row.get('family') in ('bbqr','ur'):assert row['accepted'],row
  if row.get('family','').startswith('incomplete-'):assert row['rejected'],row
 assert not errors,errors
 (OUT/'protocol-checks.json').write_text(json.dumps({'version':'0.20.17-rc43.1','checks':result,'pageErrors':errors},indent=2)+'\n')
 print(json.dumps(result,indent=2));print(f'{len(result)} protocol outcomes passed')
 b.close()
