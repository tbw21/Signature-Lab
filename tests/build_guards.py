"""Private, clean rebuilds, collision, file integrity and interruption checks."""
import concurrent.futures,hashlib,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def exercise():
    expected={f.name:f.read_bytes() for f in (ROOT/'dist').iterdir()}
    checks=[]
    with tempfile.TemporaryDirectory() as work:
        root=Path(work)/'lab'
        for n in ('build.py','EXPECTED-OUTPUT.json','src'):
            f=ROOT/n
            if f.is_dir():shutil.copytree(f,root/n)
            else:
                root.mkdir(exist_ok=True)
                shutil.copyfile(f,root/n)
        dest=root/'dist'
        def cmd(*args):
            return subprocess.run([sys.executable,'-IB',*(args or ('build.py',))],cwd=root,capture_output=True,timeout=20)
        def same():
            return {p.name:p.read_bytes() for p in dest.iterdir()}==expected
        def snapshot():
            return {p.name:(p.stat().st_ino,p.stat().st_mtime_ns,p.read_bytes()) for p in dest.iterdir()}
        for i in [1,2]:
            assert cmd().returncode==0 and same()
            checks.append('independent clean build '+str(i))
            before=snapshot()
            assert cmd().returncode==0 and before==snapshot()
            checks.append('identical outputs left in place '+str(i))
            shutil.rmtree(dest)
        sentinel=root/'other'
        sentinel.write_bytes(b'preserve me')
        for n in expected:
            dest.mkdir()
            (dest/n).write_bytes(b'prior')
            before=snapshot()
            assert cmd().returncode and snapshot()==before
            checks.append('conflict preserved '+n)
            shutil.rmtree(dest)
        dest.symlink_to(root,target_is_directory=True)
        assert cmd().returncode and dest.is_symlink() and not (root/'index.html').exists()
        dest.unlink()
        checks.append('linked distribution refused')
        assert cmd().returncode==0
        target=dest/'index.html'
        target.unlink()
        target.symlink_to(sentinel)
        assert cmd().returncode and sentinel.read_bytes()==b'preserve me' and target.is_symlink()
        checks.append('linked member preserved')
        shutil.rmtree(dest)
        for k in ('src/awareness.template.html','EXPECTED-OUTPUT.json'):
            f=root/k
            old=f.read_bytes()
            f.write_bytes(old+b'X')
            assert cmd().returncode and not dest.exists()
            checks.append('changed file refused '+k)
            f.unlink()
            f.symlink_to(sentinel)
            assert cmd().returncode and not dest.exists()
            checks.append('linked file refused '+k)
            f.unlink()
            f.write_bytes(old)
        code="import runpy, os\ndef fail(fd): raise OSError(28,'simulated')\nos.fsync=fail\nrunpy.run_path('build.py')"
        p=cmd('-c',code)
        assert p.returncode and b'simulated' in p.stderr and not dest.exists()
        checks.append('simulated storage error before publish')
        code="import runpy,os,pathlib;pathlib.Path.rename=lambda *args:os._exit(23);runpy.run_path('build.py')"
        assert cmd('-c',code).returncode==23 and not dest.exists()
        checks.append('interruption before rename leaves distribution absent')
        with concurrent.futures.ThreadPoolExecutor(4) as ex:
            results=list(ex.map(lambda _:cmd(),range(4)))
        assert sum(p.returncode==0 and b'Built:' in p.stdout for p in results)==1
        assert same() and sentinel.read_bytes()==b'preserve me'
        checks.append('four simultaneous writers yield one complete new distribution')
    return checks
if __name__=='__main__':
    if not __debug__:raise SystemExit(2)
    print(exercise())
