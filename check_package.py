"""Check packaging on temporary copies. Leave the tested tree untouched."""
import json,sys,tempfile,subprocess
from pathlib import Path
import package
from qualify import require,read,encode

def main():
    source=package.load()
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)/'fixture'
        for name,data in source.items():
            f=root/name
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(data)
        def run():
            return subprocess.run([sys.executable,'-B',str(root/'package.py'),str(Path(t)/'out')],capture_output=True,timeout=30)
        passed=run()
        require(passed.returncode==0,passed.stderr.decode())
        # Exercise the excluded runtime directory and compare both outputs.
        (root/'test-artifacts').mkdir()
        (root/'test-artifacts'/'private-sentinel').write_text('never ship')
        require(run().returncode==0,'private test artifacts changed package')
        results=[]
        def refusal(name,path,edit):
            f=root/path
            data=f.read_bytes()
            try:
                if edit is None:f.unlink()
                elif edit=='changed':f.write_bytes(data+b' ')
                else:
                    obj=read(f);edit(obj);f.write_bytes(encode(obj))
                p=run()
                require(p.returncode and b'Output conflict' not in p.stderr,name)
                results.append(name)
            finally:f.write_bytes(data)
        refusal('missing build protections','qualification/build.json',lambda d:d['result']['buildGuards'].pop())
        refusal('missing workflow','qualification/browser.json',None)
        refusal('incomplete workflow','qualification/rc43.json',lambda d:d.update(complete=False))
        refusal('stale application','dist/Signature-Lab-RC43.1.html','changed')
        refusal('stale introduction','dist/index.html','changed')
        refusal('changed test','tests/test_browser.py','changed')
        refusal('changed source','src/js/17-camera.src.js','changed')
        refusal('different run','qualification/stress.json',lambda d:d['binding'].update(run='other'))
        refusal('missing accessibility report','qualification/axe.json',lambda d:d['result'].pop(next(iter(d['result']))))
        refusal('accessibility issue','qualification/axe.json',lambda d:d['result'].update({next(iter(d['result'])):['violation']}))
        refusal('same count, wrong check','qualification/browser.json',lambda d:d['result']['checks'].__setitem__(1,'other'))
        refusal('partial scan','qualification/rc43.json',lambda d:d['result']['renderedQr'][0].update(decoded=0))
        refusal('missing review','qualification/krux.json',lambda d:d['result']['summary'].update(review=0))
        refusal('stale device result','qualification/specter.json',lambda d:d['result']['engine'].update(htmlSHA256='0'*64))
        refusal('missing completion record','qualification/completion.json',None)
        refusal('changed receipt','qualification/build.json','changed')
        refusal('changed checksum','dist/SHA256SUMS.txt','changed')
        refusal('changed publisher tool','package.py','changed')
        require(run().returncode==0,'failed to reproduce after restoring fixtures')
        oldzip=Path(t)/'out'/(package.NAME+'-deployment.zip')
        oldzip.write_bytes(b'prior contents')
        result=run()
        require(result.returncode and b'Output conflict' in result.stderr and oldzip.read_bytes()==b'prior contents','output preservation')
        results.append('conflicting deployment preserved')
        print(json.dumps(dict(refusals=len(results),checks=results,identicalReplay=True,privateArtifactsExcluded=True)))
if __name__=='__main__':main()
