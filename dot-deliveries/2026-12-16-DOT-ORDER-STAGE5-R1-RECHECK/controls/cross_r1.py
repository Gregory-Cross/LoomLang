"""Cross-check baseline and diagnostic boundaries. Usage: python -B cross_r1.py FRESH_DIR ORIGINAL_EDITION5_JSON.
FRESH_DIR is the result of the independent reviewer's fresh_r1.py.
Only candidate stage5.py is run. Do not import the candidate or its controls.
"""
import argparse, base64, copy, hashlib, json, resource, shutil, subprocess, sys, tempfile, zlib
from pathlib import Path

def h(b): return hashlib.sha256(b).hexdigest()
def wire(obj): return (json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode()
def demand(v,context):
    if not v: raise AssertionError(context)

def main():
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fresh',type=Path)
    parser.add_argument('original',type=Path)
    a=parser.parse_args()
    fresh=a.fresh.resolve()
    gate=fresh/'tools'
    old=a.original.read_bytes()
    script=(gate/'stage5.py').read_bytes()
    baseline=(gate/'baseline5.txt').read_bytes()
    table=json.loads(baseline)
    raw={k:zlib.decompress(base64.b64decode(v,validate=True)) for k,v in table.items()}
    demand(raw.pop('edition')==old,'edition template differs')
    bare=raw.pop('checker')
    # Start from executable bytes, reconstruct the placeholder template and compare.
    prefix=("BASELINE = '"+h(baseline)+"'\nROWS = "+repr([h(row) for row in baseline.split(b'\n')])).encode()
    demand(script.count(prefix)==1,'checker pins')
    demand(bare==script.replace(prefix,b"BASELINE = '@BASELINE@'\nROWS = None"),'checker template')
    edition=json.loads(old)
    edition['tools']['stage5.py']=h(script)
    demand(wire(edition)==(gate/'edition5.json').read_bytes(),'unexpected edition change')
    verified=set()
    def bind(path,key):
        data=path.read_bytes()
        demand(h(data)==key and data==raw[key],str(path.name))
        verified.add(key)
    for k,v in edition['tools'].items():
        if k!='stage5.py':bind(gate/k,v)
    for side in ('rewrite','check'):
        wd=fresh/side
        for k,v in edition[side]['sources'].items():bind(wd/'root'/k,v)
        for profile in ('regular','probe'):
            for k,v in edition[side]['staged'][profile].items():bind(wd/'typed'/profile/k,v)
            bind(wd/'scans'/(profile+'.tsv'),edition[side]['tsv'][profile])
    for k,v in edition['result'].items():
        bind(fresh/'replay'/k,v)
        bind(fresh/'check/root'/k,v)
    demand(verified==set(raw),'unused or missing table objects')
    report={'baseline':{'raw_verified_objects':len(verified),'original_edition':h(old),
        'r1_edition':h(wire(edition)),'checker':h(script),'baseline':h(baseline),
        'changed_edition_bindings':['tools/stage5.py']},'trials':[]}
    with tempfile.TemporaryDirectory(dir='.') as t:
        d=Path(t).resolve()
        subject=fresh/'check'
        shutil.copytree(gate,d/'tools')
        shutil.copytree(subject/'root',d/'root')
        shutil.copytree(subject/'scans',d/'scans')
        for pr in ('regular','probe'):
            prof=d/'typed'/pr
            prof.mkdir(parents=True)
            for name in edition['check']['staged'][pr]:shutil.copyfile(subject/'typed'/pr/name,prof/name)
            demand(not list(prof.glob('*.cmt*')) and len(list(prof.iterdir()))==18,'no annotations')
        def trial(label, file=None, data=None, want=None):
            if file:
                target=d/file; saved=target.read_bytes()
                demand(data!=saved,label)
                target.write_bytes(data)
            run=subprocess.run([sys.executable,'-B','tools/stage5.py','check','root','typed','scans'],
                               cwd=d,capture_output=True,timeout=60)
            if file:target.write_bytes(saved)
            row={'case':label,'exit':run.returncode,'stdout':run.stdout.decode()}
            if want is None:
                demand(run.returncode==0 and not run.stderr and run.stdout,label)
            else:
                demand(run.returncode==1 and not run.stdout and len(run.stderr.splitlines())==1,(label,run.stderr[:200]))
                diag=json.loads(run.stderr)
                demand(set(diag)=={'profile','file','line','column','expected','found','reason'},label)
                for key,value in want.items():
                    # Compare canonical JSON spelling, not Python equality (false != 0).
                    def typed(v): return json.dumps(v,sort_keys=True,allow_nan=False)
                    demand(typed(diag[key])==typed(value),(label,key,diag[key],value))
                row.update({'mutation_file':file,'changed_sha256':h(data),'diagnostic':diag})
            report['trials'].append(row)
        trial('source-and-inventories-without-annotations')
        def flagdiff(pr,site,old,new):
            return dict(profile=pr,file=site['file'],line=site['line'],column=site['column'],
                        reason='unreviewed position',expected=old,found=new)
        for mode,pr,i,key,val in (('check','probe',-1,'unknown',1),('rewrite','regular',0,'mask',False),
                                  ('check','regular',0,'effect',17.0)):
            candidate=copy.deepcopy(edition)
            source=edition[mode]['flags'][pr][i]
            row=candidate[mode]['flags'][pr][i]
            if key=='unknown':
                demand(row[key] is True,key);row[key]=val
            if key=='mask':
                demand(row['operands'][1][2]==0,key);row['operands'][1][2]=val
            if key=='effect':
                demand(row['effects'][0][2]==17,key);row['effects'][0][2]=val
            trial(mode+'-'+key+'-numeric-equality','tools/edition5.json',wire(candidate),flagdiff(pr,source,source,row))
        candidate=copy.deepcopy(edition)
        old=candidate['check']['flags']['probe'].pop(2)
        trial('middle-flag-deletion','tools/edition5.json',wire(candidate),flagdiff('probe',old,old,None))
        candidate=copy.deepcopy(edition)
        new=copy.deepcopy(candidate['check']['flags']['probe'][1])
        new['line']=42;new['column']=3
        candidate['check']['flags']['probe'].insert(2,new)
        trial('middle-flag-insertion','tools/edition5.json',wire(candidate),flagdiff('probe',new,None,new))
        target='root/src/json_in.ml'
        raw_source=(d/target).read_bytes()
        x=b'let depth_bound = 64\n';y=b'let depth_bound = 65\n'
        demand(raw_source.count(x)==1,'json_in.ml control')
        trial('changed-reader-bound',target,raw_source.replace(x,y),
              dict(profile='source',file='src/json_in.ml',line=5,column=20,reason='unreviewed source',
                   expected=x.decode(),found=y.decode()))
        tsv='scans/regular.tsv'
        raw_scan=(d/tsv).read_bytes()
        n=raw_scan.count(b'\n')
        demand(raw_scan.endswith(b'\n') and n<250000,'TSV')
        for count,reason in ((250000,'inventory drift'),(250001,'invalid inventory: CAPPED tree inventory')):
            trial(str(count)+'-rows-unchanged-flags',tsv,raw_scan+b'M\n'*(count-n),
                  dict(profile='regular',file='regular.tsv',line=n+1,column=1,
                       reason=reason,expected=None,found='M\n'))
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
