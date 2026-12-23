import json, pathlib, subprocess, sys
q=pathlib.Path(sys.argv[1]);d=q/'delivery'
base=next((q/'inputs').rglob('tuple-linked-exact.jsonl'))
rows=[json.loads(x) for x in base.read_text().splitlines()]
def pack(rs):
    return ''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rs)
cases=[]
for phase in ('Stage','Commit'):
    for v in (False,True):
        r=json.loads(json.dumps(rows))
        for frag in r[2]['fragments']:
            if frag['phase']==phase: (frag if phase=='Stage' else frag['publication'])['interned']=v
        cases.append((f'{phase} interned {v}',r,2))
# Synthetic shape fixture: five paid events, value 1 formed at line4, subsequent local read line5.
from generate import make
r=[json.loads(x) for x in make(5,'linked-exact').splitlines()]
i=next(i for i,x in enumerate(r) if x.get('event')=='local')
for label,publication,code in [
 ('duplicate formation',{'reference':['formed',1],'header':{'kind':'tuple'}},2),
 ('forward alias',{'reference':['formed',2]},2),
 ('known alias',{'reference':['formed',1]},0),
]:
    a=json.loads(json.dumps(r));a[i]['fragments'][0]['publication']=publication
    cases.append((label,a,code))
a=json.loads(json.dumps(rows));stage=next(f for f in a[2]['fragments'] if f['phase']=='Stage');stage['reference']=['formed',2]
cases.append(('Stage mismatch',a,2))
for label,rs,code in cases:
    f=q/'work'/'fresh-control.jsonl';f.write_text(pack(rs))
    completed=subprocess.run([sys.executable,'-B',str(d/'draw.py'),str(f),'--edition','E3','--provenance','synthetic'],capture_output=True,timeout=10)
    assert completed.returncode==code,(label,completed.stdout)
    if code==0:
        assert completed.stdout.count(b'formed value ID 1')==2 # SVG title and text; one mark
        assert b'formed value ID 2' not in completed.stdout
    print(label,completed.returncode,completed.stdout.decode().strip() if code else 'one formation mark only')
