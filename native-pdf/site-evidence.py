import json,os,pathlib,datetime,hashlib
p=pathlib.Path('website/release')
def data(name,pdf):
    lines=(p/(name+'.log')).read_text().splitlines()
    x=next(json.loads(l) for l in lines if l.startswith('{') and 'max_abs_logit_error' in l)
    assert 'Symbolic checks: 396' in lines
    assert x['top1_matches']==x['positions'] and x['max_abs_logit_error']<.003
    assert 'Embedded PDF button JavaScript: mock AcroForm execution PASS' in '\n'.join(lines)
    f=p/pdf
    return {**x,'pdf_bytes':f.stat().st_size,'pdf_sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
result={'schema':'bila-evidence/1','date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':os.environ.get('GITHUB_SHA','local'),'run_id':os.environ.get('GITHUB_RUN_ID','local'),'symbolic_checks':396,'literal':data('literal','BILA-Nano.pdf'),'mixed':data('mixed','BILA-CVNSS.pdf'),'browser':'pending'}
(p/'evidence.json').write_text(json.dumps(result,indent=2))
