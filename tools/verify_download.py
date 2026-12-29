#!/usr/bin/env python3
"""Verify one local file against a detached OpenPGP signature and independent fingerprint.
No key import or signing. Use a public key previously imported into GnuPG. A valid
signature alone says nothing about firmware, application quality or the identity of
the key's owner. Compare an optionally supplied hosted copy with the signed bytes.
"""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
def verify(artifact,signature,fingerprint,hosted=None):
    fp=fingerprint.replace(' ','').upper()
    if not re.fullmatch(r'(?:[0-9A-F]{40}|[0-9A-F]{64})',fp): raise ValueError('Provide the full trusted primary fingerprint.')
    for item in (artifact,signature,hosted):
        if item is not None and (item.is_symlink() or not item.is_file()): raise ValueError('Expected a local regular file.')
    with artifact.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    result=subprocess.run(['gpg','--no-options','--batch','--no-autostart','--no-auto-key-retrieve','--disable-dirmngr',
        '--status-fd','1','--verify','--',str(signature.absolute()),str(artifact.absolute())],
        capture_output=True,text=True,timeout=60)
    valid=[line.split() for line in result.stdout.splitlines() if line.startswith('[GNUPG:] VALIDSIG ')]
    refused={'BADSIG','ERRSIG','EXPSIG','EXPKEYSIG','REVKEYSIG','KEYEXPIRED','SIGEXPIRED','KEYREVOKED','NO_PUBKEY'}
    if result.returncode or any(line.split()[1] in refused for line in result.stdout.splitlines()
            if line.startswith('[GNUPG:] ') and len(line.split())>1) or len(valid)!=1 or len(valid[0])<12 or valid[0][-1]!=fp:
        raise ValueError('Expected one valid signature from the trusted primary key.')
    for path in (artifact,hosted):
        if path is not None:
            with path.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError('File changed or hosted bytes differ.')
    return {'verifiedSignature':True,'primaryFingerprint':fp,'sha256':digest,'hostedBytesCompared':hosted is not None,
            'keyOwnershipIndependentlyEstablishedByTool':False}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artifact',type=Path)
    parser.add_argument('signature',type=Path)
    parser.add_argument('--fingerprint',required=True)
    parser.add_argument('--hosted',type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(**vars(args))))
if __name__=='__main__':
    try:main()
    except Exception as exc:print('DOWNLOAD NOT VERIFIED. '+str(exc),file=sys.stderr);sys.exit(1)
