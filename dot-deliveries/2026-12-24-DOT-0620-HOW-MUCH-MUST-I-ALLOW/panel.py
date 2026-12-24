"""Reproduce this bounded author measurement panel, one run per shared lease."""
import json,copy,sys,hashlib
from pathlib import Path
import importlib.util
from grant import formula
from sizes import sum_bound,table_bound
p=Path(__file__).parent
spec=importlib.util.spec_from_file_location('runone',p/'run-one.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
i=p.parent/'inputs/examples';exe=Path(sys.argv[1]);lock=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(exist_ok=True)
cases=[]
def offer(k,name,data,kind,edition):
    if kind=='exact': grant=formula(k,data['data'],edition)
    elif kind=='prime':grant=formula(k,data['data'],'E4-joined')
    elif kind=='table':grant=table_bound(data['data'])
    elif kind=='sum':grant=sum_bound(data['data'])
    else:grant=data['grant']['W'],data['grant']['C']
    data=copy.deepcopy(data);data['grant']={'W':grant[0],'C':grant[1]}
    path=out/(name+'.json');path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    cases.append((k,name,path,edition,kind,grant))
for k in range(1,15):
    s=next(i.glob(f'{k:02d}-*'))
    for j in (1,2):
        data=json.loads((s/f'input-{j}.json').read_text())
        kind='exact' if k<=7 else 'prime' if k==8 else 'table' if k==14 else 'observed-only'
        edition='E4' if k<=7 else 'E4-joined' if k==8 else 'E3'
        offer(k,f'{k:02d}-shelf-{j}',data,kind,edition)
for k,v in [(1,2**64),(2,2**64),(3,256),(4,list(range(128))),(5,{'case':'option','number':1,'payload':2**64}),(6,[2**65,2**64]),(7,[2**65,2**64]),(14,[64,[[i,2*i+1] for i in range(64)],list(range(64))]),(3,[1]),(4,[2,[],3])]:
    suff='wrong' if k==3 and type(v) is list or k==4 and len(v)==3 else 'larger'
    kind='sum' if k==3 and suff=='larger' else 'table' if k==14 else 'exact'
    offer(k,f'{k:02d}-{suff}',{'data':v,'grant':{'W':0,'C':0}},kind,'E3' if k==14 else 'E4')
original=json.loads((next(i.glob('08-*'))/'input-1.json').read_text());original['data']['evidence']['proof']['factors'][0]['k']=2
offer(8,'08-wrong-exp',original,'prime','E4-joined')
manifest=[{'program':k,'name':n,'input_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'edition':ed,'standing':kind,'grant':g} for k,n,f,ed,kind,g in cases]
(out/'PANEL.json').write_text(json.dumps(manifest,indent=2)+'\n')
with (out/'RUNS.jsonl').open('w') as f:
    for k,name,path,edition,kind,g in cases:
        try:
            r=m.run(k,path,edition,exe,lock)
        except Exception as e:
            r={'complete':False,'exception':type(e).__name__,'message':str(e)}
        r.update(name=name,standing=kind)
        f.write(json.dumps(r,ensure_ascii=False)+'\n');f.flush()
        print(name, r.get('paid'),r.get('ending'),r.get('complete'),flush=True)
