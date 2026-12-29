#!/usr/bin/env python3
"""Build the deterministic, self-contained Signature Lab HTML distribution.
Python 3.10+ standard library only. No network access or package installation needed.
"""
from pathlib import Path
import base64,hashlib,json,os,tempfile
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'src';DIST=ROOT/'dist'

def read_tree(folder):
    return sorted((p for p in folder.rglob('*') if p.is_file()),key=lambda p:p.relative_to(folder).as_posix())

if not __debug__: raise RuntimeError("Python assertions must be enabled")
def combined(prefix):
    return '\n'.join(value.rstrip() for k,value in source_inputs.items() if k.startswith('src/'+prefix+'/'))+'\n'

if SRC.is_symlink() or any(p.is_symlink() for p in SRC.rglob('*')): raise ValueError('Symlink in source tree')
source_inputs={p.relative_to(ROOT).as_posix():p.read_text() for p in read_tree(SRC)}
source_sha=hashlib.sha256(json.dumps(source_inputs,sort_keys=True,separators=(',',':')).encode()).hexdigest()
if any(Path(k).name.startswith('.') or Path(k).suffix not in ('.js','.css','.html','.b64','.json') for k in source_inputs):
    raise ValueError('Unexpected source input')
script=combined('js').replace('__SOURCE_SHA256__',source_sha)
style=combined('css')
csp=base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
template=source_inputs['src/index.template.html']
assert '__INLINE_SCRIPT__' in template and '__INLINE_STYLE__' in template
brand_logo=source_inputs['src/assets/brand-logo.b64'].strip()
assert brand_logo, 'Shared wheel logo asset is empty.'
html=(template.replace('__CSP_SCRIPT_HASH__',csp)
      .replace('__INLINE_SCRIPT__',script).replace('__INLINE_STYLE__',style)
      .replace('__BRAND_LOGO_DATA__',brand_logo))
awareness_content=source_inputs['src/awareness.template.html'].replace('__BRAND_LOGO_DATA__',brand_logo)
assert '__SOURCE_SHA256__' not in html and '__CSP_SCRIPT_HASH__' not in html and '__BRAND_LOGO_DATA__' not in html and '__BRAND_LOGO_DATA__' not in awareness_content
def digest(data):
    return hashlib.sha256(data).hexdigest()

out=DIST/'Signature-Lab-RC43.1.html'
artifact_sha=digest(html.encode())
awareness_sha=digest(awareness_content.encode())
release={
    'name':'Signature Lab',
    'version':'0.20.17-rc43.1',
    'status':'release-candidate-unqualified',
    'sourceSha256':source_sha,
    'scriptCspSha256':csp,
    'htmlSha256':artifact_sha,
    'awarenessHtmlSha256':awareness_sha,
    'build':'Python standard-library deterministic inline build',
    'sourceHashDefinition':'SHA-256 of canonical JSON mapping every file under src/ (including placeholders) to its UTF-8 source text',
    'trust':'Publisher authentication and physical-device qualification remain outstanding.'
}
outputs={out.name:html.encode(), 'index.html':awareness_content.encode(),
         'release.json':(json.dumps(release,indent=2)+'\n').encode()}
outputs['SHA256SUMS.txt']=''.join(f'{digest(data)}  {name}\n' for name,data in outputs.items()).encode()
sidecar=ROOT/'EXPECTED-OUTPUT.json'
if sidecar.is_symlink() or not sidecar.is_file():
    raise SystemExit('Missing or linked build identity. No output written.')
expected=dict(schema='tbw-expected-output-v1',filename=out.name,sha256=artifact_sha,
              bytes=len(outputs[out.name]),version=release['version'],sourceSha256=source_sha,
              awarenessHtmlSha256=awareness_sha,status=release['status'],publisherAuthenticated=False,
              releaseSha256=digest(outputs['release.json']),checksumsSha256=digest(outputs['SHA256SUMS.txt']))
if json.loads(sidecar.read_bytes())!=expected:
    raise SystemExit('Unexpected inputs or build identity. No output written.')

def verify(folder):
    if (folder.is_symlink() or not folder.is_dir()
            or {p.name for p in folder.iterdir()}!=set(outputs)):
        raise SystemExit('Output conflict. Use a fresh copy without dist or the exact frozen distribution.')
    for name,data in outputs.items():
        p=folder/name
        if p.is_symlink() or not p.is_file() or p.read_bytes()!=data:
            raise SystemExit('Output conflict at '+name+'. No output replaced.')

# Only publish a complete sibling directory. Never open existing dist members for writing.
if os.path.lexists(DIST):
    verify(DIST)
    action='Verified unchanged'
else:
    with tempfile.TemporaryDirectory(dir=ROOT,prefix='.build-') as tmp:
        staged=Path(tmp)/'dist'
        staged.mkdir()
        for name,data in outputs.items():
            with (staged/name).open('xb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        verify(staged)
        if os.path.lexists(DIST):
            raise SystemExit('Output appeared during build. No files replaced.')
        staged.rename(DIST)
    verify(DIST)
    action='Built'
print(f'{action}: {out}')
print(f'HTML SHA-256: {artifact_sha}')
print(f'Awareness HTML SHA-256: {awareness_sha}')
print(f'Source inputs: {source_sha}')
