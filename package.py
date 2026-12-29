"""Reproduce the two RC43.1 archives from the recorded run. No raw test artifacts."""
import io, sys, zipfile, tempfile, os
from pathlib import Path
from qualify import (ROOT,APP,Q,CASES,SUITES,DEVICES,sha,digest,require,encode,read,snapshot,binding)

NAME='Signature-Lab-RC43.1'
DEPLOY=('Signature-Lab-RC43.1.html','index.html','release.json','SHA256SUMS.txt')
DOCS=('README.md','CHANGELOG.md','LICENSE.txt','DEPLOYMENT.md','QUALIFICATION.md',
      'FIRMWARE.md','PUBLISHING.md','preservation.json','supplemental.json')

def check_devices(d,b):
    for n in DEVICES:
        x=d[n];s=x['summary'];rows=x['cases']
        require(x['engine']['htmlSHA256']==b['htmlSha256'] and x['engine']['hardware'] is False
                and s['complete'] is True,n+' scope')
        if n=='seed':
            require(s['roundtrips']==24 and s['checks']==9 and len(rows)==33 and all(r['matched'] for r in rows[:9]),n)
            matrix=[(a,v,t) for a in ('small','medium','large','batch','consolidation','boundary')
                    for v in (0,2) for t in ('ur','bbqr')]
            require([(r['scenario'],r['version'],r['transport']) for r in rows[9:]]==matrix,n+' coverage')
            require(all(r['ok'] and r['meta']=='expected' and r['state']=='match' and r['n']==r['sigs']>0
                        for r in rows[9:]) and sum(r['sigs'] for r in rows[9:])==s['verifiedInputs'],n+' result')
            continue
        require([r['version'] for r in rows]==[0,0,0,2,2,2],n+' versions')
        if n=='cc':
            require(s['requests']==6 and s['signaturesTested']==0 and all(r['read'] for r in rows),'reader scope')
            continue
        require(s['matched']==s['review']==6 and s['verifiedInputs']==sum(r['verified'] for r in rows)==8,n)
        for i,r in enumerate(rows):
            changes=([['global',6,'added']] if n=='krux' and r['version']==2 else [])
            changes+=[['input',6,'removed']]*(2 if i%3==2 else 1)+[['output',2,'removed']]
            require(r['result']=='match' and r['state']=='review' and r['meta']=='unexpected'
                    and r['changes']==changes,n+' file review')
            if n=='krux': require(r['profileChecked'] is True,'Krux warning comparison')

def validate(d,b):
    c=read(ROOT/'tests/contract.json')
    rel=read(APP.parent/'release.json')
    build=d['build'];ver=rel['version']
    require(ver==build['version']==d['browser']['version']==d['protocols']['version']=='0.20.17-rc43.1','version')
    require(rel['status']=='release-candidate-unqualified' and build['deterministic'] is True,'release status')
    for key,k in [('htmlSha256','htmlSha256'),('awarenessHtmlSha256','introSha256'),('sourceSha256','sourceSha256')]:
        require(rel[key]==build[key]==b[k],key)
    require(len(build['buildGuards'])==len(set(build['buildGuards']))==17,'build protections')
    for n,count in [('browser',139),('presentation',38),('stress',16)]:
        require(d[n]['checks']==c[CASES[n]] and len(d[n]['checks'])==count,n+' contract')
    p=d['protocols']
    require(not p['pageErrors'] and len(p['checks'])==19 and len(p['instrumentedSha256'])==64
            and p['instrumentedSha256']!=b['htmlSha256'],'protocol copy')
    require([[r.get('version'),r.get('label',r.get('family'))] for r in p['checks']]==c[CASES['protocols']],'protocol outcomes')
    require(sorted(d['axe'])==sorted(c['axe']) and len(c['axe'])==19 and all(v==[] for v in d['axe'].values()),'accessibility')
    a=d['release']
    require(a['completed'] and a['pako']['matchingBytes'] and a['legacySignatureFixture']['verifiedSignature']
            and a['html']['verified'] and a['html']['sha256']==b['htmlSha256'] and a['cspDigestMatched']
            and a['candidateSigned'] is False and len(a['rejected'])==5,'release utilities')
    require(d['evidence']['status']=='consistent-public-evidence' and d['evidence']['signaturesVerified']>0
            and d['session']['status']=='consistent-session-evidence' and d['session']['replayed']==1 and d['session']['missing']==0,'replays')
    x=d['rc43']
    require(x['complete'] and x['htmlSha256']==b['htmlSha256'] and x['introSha256']==b['introSha256']
            and x['externalRequests']==x['pageErrors']==0 and x['downloadChecks']==4 and x['warmNavigation']['statePreserved']
            and x['confirmationBlockedWhenCollapsed']==[1440,320],'workflow')
    choices=('change','self','inputs','below','at','above','krux','nearIndex','farIndex','nearKrux','farKrux')
    require([(r['case'],r['timing']) for r in x['routes']]==[(k,t) for t in ('before','after') for k in choices],'preset coverage')
    widths=[320,390,768,850,851,1024,1366,1440,1920,2364]
    frames=x['renderedQr']
    require([(r['width'],r['format']) for r in frames]==[(w,f) for f in ('ur','bbqr') for w in widths]
            and all(r['decoded']==r['expected']>0 and r['canvas']>=250 for r in frames),'rendered QR')
    check_devices(d,b)
    return dict(version=ver,status=rel['status'],publisherAuthenticated=False,physicalHardwareTested=False,
        artifactFile=APP.name,artifactSha256=b['htmlSha256'],awarenessHtmlSha256=b['introSha256'],sourceSha256=b['sourceSha256'],
        run=b['run'],inputsSha256=b['inputsSha256'],deterministicBuildVerifiedTwice=True,buildGuardChecks=len(build['buildGuards']),
        checks={n:len(d[n]['checks']) for n in ('browser','presentation','stress','protocols')},
        instrumentedProtocolCopySha256=p['instrumentedSha256'],accessibilityReports=len(d['axe']),reportedViolations=0,
        routes=len(x['routes']),downloadChecks=x['downloadChecks'],qrWidths=widths,qrSamples=len(frames),
        decodedFrameObservations=sum(r['decoded'] for r in frames),warmNavigation=x['warmNavigation'],
        replay=[d['evidence'],d['session']],softwareComparisons={n:d[n]['summary'] for n in DEVICES},
        limitations='Unsigned candidate. 12 Krux and Specter metadata reviews remain open. Physical wallets, cameras, native mobile browsers, live staging and independent audit outstanding. The separate historical comparison does not certify the original RC36 campaign.')

def load():
    require(__debug__,'Assertions required')
    inputs=snapshot();freeze=read(Q/'freeze.json');b=binding(inputs,freeze['binding']['run'])
    require(freeze['files']==inputs and b==freeze['binding'],'frozen inputs')
    end=read(Q/'completion.json')
    names={'freeze.json'}|{n+'.json' for n in SUITES}
    require(end['complete'] is True and end['binding']==b and set(end['receipts'])==names,'completion record')
    require(not Q.is_symlink() and {p.name for p in Q.iterdir()}==names|{'completion.json'},'receipt inventory')
    d={}
    for n in SUITES:
        rec=read(Q/(n+'.json'))
        require(rec['complete'] is True and rec['binding']==b and rec['name']==n,n+' binding')
        d[n]=rec['result']
    summary=validate(d,b)
    receipts={'qualification/'+f:h for f,h in end['receipts'].items()}
    lock=read(ROOT/'release-lock.json')
    require(set(lock)==set(DOCS)|{'qualification/completion.json'},'package lock')
    expected={**inputs,**receipts,**lock}
    files={}
    for name,h in expected.items():
        p=ROOT/name
        require(p.is_file() and not p.is_symlink(),name)
        files[name]=p.read_bytes()
        require(digest(files[name])==h,name+' content mismatch')
    files['release-lock.json']=(ROOT/'release-lock.json').read_bytes()
    files['verification-summary.json']=encode(summary)
    files['SHA256SUMS.txt']=''.join(digest(files[n])+'  '+n+'\n' for n in sorted(files)).encode()
    return files

def pack(files,prefix=''):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as archive:
        for name,data in sorted(files.items()):
            item=zipfile.ZipInfo(prefix+name,(2026,1,1,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            archive.writestr(item,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(buf) as archive:
        require(archive.testzip() is None and len(archive.namelist())==len(files),'archive integrity')
        for n,data in files.items():require(archive.read(prefix+n)==data,n)
    return buf.getvalue()

def main():
    if len(sys.argv)>2:raise SystemExit('Usage: python package.py [OUTPUT_DIRECTORY]')
    dest=Path(sys.argv[1]).resolve() if len(sys.argv)==2 else ROOT.parent
    require(not dest.is_relative_to(ROOT),'Use a destination outside the source tree')
    source=load()
    deploy={name:source['dist/'+name] for name in DEPLOY}
    for name in ['DEPLOYMENT.md','verification-summary.json']:deploy[name]=source[name]
    outputs={dest/(NAME+'-source.zip'):pack(source,NAME+'/'),dest/(NAME+'-deployment.zip'):pack(deploy)}
    dest.mkdir(parents=True,exist_ok=True)
    for p,data in outputs.items():
        require(not p.is_symlink() and (not p.exists() or p.read_bytes()==data),'Output conflict at '+str(p))
    with tempfile.TemporaryDirectory(dir=dest) as scratch:
        for p,data in outputs.items():
            if not p.exists():
                tmp=Path(scratch)/p.name
                tmp.write_bytes(data)
                os.link(tmp,p)
            require(sha(p)==digest(data),p.name)
            print(sha(p)+'  '+p.name)
if __name__=='__main__':main()
