#!/usr/bin/env python3
"""One-time migration to a shared, byte-identical app/intro brand asset.
Afterwards, edit src/assets/brand-logo.b64 and run build.py; do not replicate it.
"""
from pathlib import Path
import re,base64
ROOT=Path(__file__).resolve().parents[1]
app=ROOT/'src'/'index.template.html'
html=app.read_text()
encoded=re.findall(r'data:image/png;base64,([A-Za-z0-9+/=]+)',html)
assert len(encoded)==2,f'Expected the existing app favicon and header logo, got {len(encoded)}'
assert encoded[0]==encoded[1],'The existing app asset references are inconsistent.'
asset=encoded[0]
assert base64.b64decode(asset).startswith(b'\x89PNG\r\n\x1a\n')
(ROOT/'src'/'assets').mkdir(exist_ok=True)
(ROOT/'src'/'assets'/'brand-logo.b64').write_text(asset)
marker='__BRAND_LOGO_DATA__'
app.write_text(re.sub(r'data:image/png;base64,[A-Za-z0-9+/=]+','data:image/png;base64,'+marker,html))
intro=ROOT/'src'/'awareness.template.html';page=intro.read_text()
pattern=r'<svg class="brand-icon"[\s\S]*?</svg>'
assert len(re.findall(pattern,page))==1,'Expected one introductory symbol.'
replacement='<img class="brand-icon" src="data:image/png;base64,__BRAND_LOGO_DATA__" alt="The Bitcoin Way wheel logo" width="35" height="35">'
page=re.sub(pattern,replacement,page)
page=page.replace('.brand-icon{width:35px;height:35px;color:var(--orange)}','.brand-icon{width:35px;height:35px;object-fit:contain;color:var(--orange)}')
intro.write_text(page)
print(f'Shared exact wheel asset: {len(asset)} base64 characters')
