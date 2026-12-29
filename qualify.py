"""One offline run per clean tree. Keep raw browser artifacts local and private."""
import hashlib, json, os, platform, subprocess, sys, uuid
from datetime import datetime, timezone
from pathlib import Path
from importlib.metadata import version

ROOT=Path(__file__).resolve().parent
ART=ROOT/'test-artifacts'
Q=ROOT/'qualification'
APP=ROOT/'dist/Signature-Lab-RC43.1.html'
CASES={'build':'build-checks.json','browser':'browser-checks.json','presentation':'presentation-results.json',
       'stress':'stress-results.json','protocols':'protocol-checks.json','rc43':'rc43.json'}
DEVICES={'seed':'seed_roundtrip','krux':'krux_roundtrip','specter':'specter_roundtrip','cc':'coldcard_reader'}
REPLAYS={'evidence':'saved-current-evidence.json','session':'session-private.json'}
SUITES=['release',*CASES,'axe',*REPLAYS,*DEVICES]
def require(ok,why):
    if not ok: raise ValueError(why)
def digest(data): return hashlib.sha256(data).hexdigest()
def sha(file): return digest(file.read_bytes())
def read(file): return json.loads(file.read_text(encoding='utf-8'))
def encode(data): return (json.dumps(data,sort_keys=True,indent=2)+'\n').encode()
def save(file,data):
    with file.open('xb') as f: f.write(encode(data))
def now():return datetime.now(timezone.utc).isoformat()
def snapshot():
    paths=[ROOT/f for f in ('build.py','requirements-dev.txt','EXPECTED-OUTPUT.json','qualify.py','package.py','check_package.py')]
    for top in ('src','tests','tools','dist'):
        folder=ROOT/top
        require(not folder.is_symlink(),top)
        for p in folder.rglob('*'):
            require(not p.is_symlink(),str(p))
            if p.is_file() and '__pycache__' not in p.parts: paths.append(p)
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)}
def binding(inputs,run):
    lock=read(ROOT/'EXPECTED-OUTPUT.json')
    require(sha(APP)==lock['sha256'] and sha(APP.parent/'index.html')==lock['awarenessHtmlSha256'],'frozen HTML mismatch')
    return dict(run=run,inputsSha256=digest(encode(inputs)),htmlSha256=sha(APP),
                introSha256=lock['awarenessHtmlSha256'],sourceSha256=lock['sourceSha256'])
def collect(name,text):
    if name in CASES:
        item=read(ART/CASES[name])
        if name=='protocols':item['instrumentedSha256']=sha(ART/'instrumented-for-tests.html')
        return item
    if name=='release':return json.loads(text)
    if name=='axe':return {p.name:read(p) for p in sorted(ART.glob('axe-*.json'))}
    if name in REPLAYS:
        item=json.loads(text)
        return {k:item[k] for k in ('status','recordedChecks','retained','replayed','missing','signaturesVerified','result') if k in item}
    rows=[json.loads(line) for line in text.splitlines() if line.startswith('{')]
    return dict(engine=rows[0],cases=rows[1:-1],summary=rows[-1])
def check_environment():
    """Fail before creating a run if an offline requirement cannot be used."""
    import ctypes,shutil
    require(__debug__ and sys.version_info>=(3,11) and not os.getenv('PYTHONOPTIMIZE'),'Use Python 3.11+ with assertions')
    requirements=(ROOT/'requirements-dev.txt').read_text().splitlines()
    pins=dict(line.strip().split('==') for line in requirements if line.strip() and not line.startswith('#'))
    require(set(pins)=={'playwright','Pillow','cryptography','axe-selenium-python'},'Test dependency inventory')
    try:
        for name,pin in pins.items():
            require(version(name)==pin,'Expected '+name+'=='+pin)
        import axe_selenium_python
        from PIL import Image
        from cryptography.hazmat.primitives.asymmetric import ec
        from playwright.sync_api import sync_playwright
        require((Path(axe_selenium_python.__file__).parent/'node_modules/axe-core/axe.min.js').is_file(),'axe script')
        require(Image.new('L',(1,1)).size==(1,1) and ec.SECP256K1().key_size==256,'Native dependencies')
        ctypes.CDLL('libzbar.so.0').zbar_image_scanner_create
        require(shutil.which('gpg') and os.access(os.environ.get('CHROMIUM_PATH',''),os.X_OK),'gpg and CHROMIUM_PATH')
        with sync_playwright() as pw:
            for engine in (pw.chromium,pw.webkit):
                browser=engine.launch(headless=True,timeout=15000)
                browser.close()
    except Exception as exc:
        raise ValueError('Offline test environment unavailable: '+str(exc)) from exc
    return pins

def main():
    if len(sys.argv)!=4:raise SystemExit('Usage: python qualify.py DEVICE_CACHE PUBLIC_FIXTURE PAKO_TGZ')
    require(__debug__ and not os.getenv('PYTHONOPTIMIZE'),'Enable assertions')
    cache,public,pako=[Path(f).resolve() for f in sys.argv[1:]]
    chromium=Path(os.environ['CHROMIUM_PATH']).resolve()
    pins=read(ROOT/'tests/device-sources.json')
    require(len(pins)==16 and chromium.is_file(),'preflight')
    for f,pin in pins.items(): require(sha(cache/f)==pin['sha256'],f)
    require(not Q.exists() and not ART.exists(),'Use a clean copy without old qualification or test-artifacts directories')
    packages=check_environment()
    inputs=snapshot()
    bind=binding(inputs,uuid.uuid4().hex)
    env=dict(python=platform.python_version(),system=platform.system(),machine=platform.machine(),
             chromiumExecutableSha256=sha(chromium),packages=packages)
    Q.mkdir();ART.mkdir(mode=0o700)
    save(Q/'freeze.json',dict(binding=bind,files=inputs,environment=env,started=now()))
    print('FROZEN',bind,flush=True)
    jobs={'release':['tests/release_checks.py',public,APP,pako]}
    jobs.update({n:['tests/test_'+n+'.py'] for n in CASES})
    jobs['axe']=None
    jobs.update({n:['tools/replay_evidence.py',ART/f] for n,f in REPLAYS.items()})
    for n,test in DEVICES.items():
        jobs[n]=['tests/'+test+'.py',APP,bind['htmlSha256'],'--archives',cache/n,'--chromium',chromium]
        if n=='krux':jobs[n].append('--profile')
    failed=[]
    for n,args in jobs.items():
        require(snapshot()==inputs,'changed input before '+n)
        print(now(),n,flush=True)
        try:
            stdout=''
            if args:
                with (ART/(n+'.log')).open('xb') as log:
                    p=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,stdout=subprocess.PIPE,stderr=log,
                                     env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},timeout=600)
                    log.write(p.stdout)
                    p.check_returncode()
                    stdout=p.stdout.decode()
            item=collect(n,stdout)
            if n=='axe':
                require(sorted(item)==sorted(read(ROOT/'tests/contract.json')['axe']) and all(v==[] for v in item.values()),'accessibility report mismatch')
            require(snapshot()==inputs,'changed input after '+n)
            save(Q/(n+'.json'),dict(name=n,binding=bind,complete=True,finished=now(),result=item))
            print('PASS',n,flush=True)
        except Exception as e:
            failed.append(n);print('FAILED',n,str(e)[:400],flush=True)
    require(not failed,'Failed stages: '+str(failed))
    require(snapshot()==inputs,'changed inputs')
    save(Q/'completion.json',dict(binding=bind,complete=True,finished=now(),
        receipts={p.name:sha(p) for p in sorted(Q.glob('*.json'))}))
if __name__=='__main__':main()
