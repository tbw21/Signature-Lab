#!/usr/bin/env python3
"""Verify deterministic source packaging and the generated CSP without third-party tools."""
from pathlib import Path
from html.parser import HTMLParser
import base64,hashlib,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'test-artifacts';OUT.mkdir(exist_ok=True)

def run_build():
    subprocess.run([sys.executable,str(ROOT/'build.py')],check=True,capture_output=True,text=True)
    artifact=ROOT/'dist'/'Signature-Lab-RC43.1.html'
    return artifact.read_bytes(),hashlib.sha256(artifact.read_bytes()).hexdigest(),(ROOT/'dist'/'index.html').read_bytes()
first,first_hash,first_intro=run_build();second,second_hash,second_intro=run_build()
assert first_intro==second_intro
assert first==second and first_hash==second_hash,'The same source did not reproduce byte-for-byte.'
html=second.decode();release=json.loads((ROOT/'dist'/'release.json').read_text())
assert release['htmlSha256']==second_hash,'release.json has a stale artifact hash.'
assert release['version']=='0.20.17-rc43.1'
awareness=(ROOT/'dist'/'index.html').read_bytes();awareness_text=awareness.decode()
awareness_sha=hashlib.sha256(awareness).hexdigest()
assert awareness_sha==release['awarenessHtmlSha256'],'Awareness page hash is stale.'
brand_logo=(ROOT/'src'/'assets'/'brand-logo.b64').read_text().strip()
expected_awareness=(ROOT/'src'/'awareness.template.html').read_text().replace('__BRAND_LOGO_DATA__',brand_logo).encode()
assert awareness==expected_awareness,'Public introduction differs from its templated build.'
app_logo_sources=re.findall(r'(?:src|href)="data:image/png;base64,([^\"]+)"',html)
intro_logo_sources=re.findall(r'src="data:image/png;base64,([^\"]+)"',awareness_text)
assert app_logo_sources==[brand_logo,brand_logo], 'App favicon/header logo are not the shared wheel asset.'
assert intro_logo_sources==[brand_logo], 'Intro is not using the byte-identical app wheel asset.'
assert 'Signature-Lab-RC43.1.html#test-wallet' in awareness_text,'Wallet deep link missing.'
assert 'Signature-Lab-RC43.1.html#recorded-example' in awareness_text,'Recorded-example deep link missing.'
assert '<span class="long-version">v0.20.17-rc43.1</span>' in html and '<span class="short-version">RC43.1</span>' in html, 'Visible release badge is stale.'
assert all(('RC'+str(number)+' · ') not in html for number in range(40,44))
assert 'test'.upper() not in html+awareness_text, 'Uppercase status label present'
assert html.count('<span>RUN</span><strong x-text="testNumberDisplay">')==2
assert '<strong>Signature Lab · RC43.1</strong>' in awareness_text and 'Unsigned build' in awareness_text
assert 'Publisher authentication not verified' in html and 'Release candidate undergoing qualification' in html
assert '<span class="pill">Example data</span>' in awareness_text and '<div class="small-title">Sample transaction</div>' in awareness_text
script_match=re.search(r'<script type="module" crossorigin>([\s\S]*?)</script>',html)
assert script_match,'Inline application script missing.'
csp=base64.b64encode(hashlib.sha256(script_match.group(1).encode()).digest()).decode()
assert csp==release['scriptCspSha256'],'Release CSP hash differs from script.'
assert "'sha256-"+csp+"'" in html,'CSP meta hash does not match inline script.'
assert '__SOURCE_SHA256__' not in html and '__CSP_SCRIPT_HASH__' not in html

class AuditParser(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.external=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag in {'script','img','iframe','audio','video','source','embed'}:
            resource=attrs.get('src','')
            assert not resource.startswith(('https:','http:','//')),f'External static resource: {tag} {resource}'
        if tag=='link':
            resource=attrs.get('href','')
            assert not resource.startswith(('https:','http:','//')),f'External linked asset: {resource}'
        if 'id' in attrs:self.ids.append(attrs['id'])
        if tag=='a' and attrs.get('target')=='_blank':
            assert 'noopener' in attrs.get('rel',''),f'External link lacks noopener: {attrs}'
            assert 'noreferrer' in attrs.get('rel',''),f'External link lacks noreferrer: {attrs}'
            self.external.append(attrs.get('href',''))
parser=AuditParser();parser.feed(html)
duplicates=sorted({value for value in parser.ids if parser.ids.count(value)>1})
assert not duplicates,f'Duplicate static IDs: {duplicates}'
awareness_parser=AuditParser();awareness_parser.feed(awareness_text)
awareness_duplicates=sorted({value for value in awareness_parser.ids if awareness_parser.ids.count(value)>1})
assert not awareness_duplicates,f'Duplicate introduction IDs: {awareness_duplicates}'
assert all(url.startswith('https://') for url in parser.external),'Unexpected external URL scheme.'
assert awareness_parser.external==['https://github.com/tbw21/Signature-Lab']
assert 'download="Signature-Lab-RC43.1.html"' in awareness_text
assert "connect-src 'none'" in html and "worker-src 'none'" in html and "frame-src 'none'" in html
manifest=(ROOT/'dist'/'SHA256SUMS.txt').read_text().splitlines()
assert {line.split('  ')[1] for line in manifest}=={'index.html','Signature-Lab-RC43.1.html','release.json'} and len(manifest)==3
for line in manifest:
    digest,name=line.split('  ')
    assert hashlib.sha256((ROOT/'dist'/name).read_bytes()).hexdigest()==digest
assert 'sourceSha256' in release and release['status']=='release-candidate-unqualified'
assert '<script' not in awareness_text and 'script-src \'none\'' in awareness_text
from build_guards import exercise
guards=exercise()
assert len(guards)==17
assert 'Save evidence' not in html and 'Signatures matched. File changes need review.' not in html
assert 'Compare the changes with your original request. Choose <strong>Save test details</strong>' in html
assert 'Review file changes' in html and 'A match does not rule out seed leakage or prove that your signer is safe.' in html
result={
    'buildGuards': guards,
    'version':release['version'],
    'deterministic':True,
    'htmlSha256':second_hash,
    'awarenessHtmlSha256':awareness_sha,
    'awarenessUniqueStaticIds':len(awareness_parser.ids),
    'sharedBrandAsset':'src/assets/brand-logo.b64 (byte-identical in app favicon/header and intro)',
    'sourceSha256':release['sourceSha256'],
    'cspSha256':csp,
    'uniqueStaticIds':len(parser.ids),
    'externalUserInitiatedLinks':len(parser.external),
    'sourceJavaScriptModules':len(list((ROOT/'src'/'js').glob('*.js'))),
    'sourceCssModules':len(list((ROOT/'src'/'css').glob('*.css'))),
    'note':'Hashes authenticate reproducibility of this source tree, not the publisher or physical devices.'
}
(OUT/'build-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));print('Build packaging checks passed twice, byte-for-byte.')
