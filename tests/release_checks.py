"""Use original public RC36 artifacts as a signature fixture, never as RC43.1 approval."""
import sys,json,hashlib,subprocess,os,tempfile,base64,re
from pathlib import Path
if not __debug__: raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from verify_download import verify
from verify_output import verify as check_html
archive,html,tar=map(Path,sys.argv[1:])
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
artifact=archive/'TBW-Signature-Lab-v0.20.12-rc36.html'
signature=artifact.with_suffix('.html.sig')
key=archive/'tbw-release-key.asc'
fp='4A90B73E93B874E5C9AF42831EE7B858B999BC2B'
assert sha(artifact)=='c2c4ae702b966d25a2ecb020dc70190e5f56eb0290fc6295cf55def0bf72612b'
assert sha(key)=='76af683c279f1c1df6b455c7e744197930ddc56ef0ddf4fb9713cda8d07b4ea3'
assert sha(signature)=='0a8521678ecedf8b3da64526fe9a34adca17c86875b93482e163fba4fcde2ae6'
assert sha(tar)=='0d4028dc0352a740c30cbfd772917f2744986d42bfa0b06ec7642bffe7ad3941'
vendor=json.loads(subprocess.check_output([sys.executable,str(root/'tools/verify_vendor.py'),str(tar)]))
assert vendor['matchingBytes']
build=check_html(html)
s=html.read_text()
module=re.findall(r'<script[^>]*>(.*?)</script>',s,re.S)
assert len(module)==1
pinned=base64.b64encode(hashlib.sha256(module[0].encode()).digest()).decode()
assert "script-src 'sha256-"+pinned+"' 'unsafe-eval';" in s and "connect-src 'none'" in s
with tempfile.TemporaryDirectory() as d:
    os.environ['GNUPGHOME']=d
    subprocess.run(['gpg','--no-options','--batch','--no-autostart','--dearmor','--output',str(Path(d)/'pubring.gpg'),str(key.absolute())],check=True,capture_output=True)
    copy=Path(d)/'copy.html'
    copy.write_bytes(artifact.read_bytes())
    original=verify(artifact,signature,fp,copy)
    assert original['verifiedSignature'] and original['hostedBytesCompared']
    for args in [(html,signature,fp),(artifact,signature,'F'*40),(artifact,signature,fp,html),(artifact,signature,fp[-8:]),(artifact,Path(d)/'missing.sig',fp)]:
        try:verify(*args)
        except ValueError:continue
        raise AssertionError("Incorrect signature or hosted file accepted")
print(json.dumps(dict(completed=True,html=build,cspDigestMatched=True,pako=vendor,legacySignatureFixture=original,
    rejected=['old signature for new candidate','different fingerprint','different hosted bytes','short fingerprint','missing signature'],
    candidateSigned=False,firmwareCertified=False)))
