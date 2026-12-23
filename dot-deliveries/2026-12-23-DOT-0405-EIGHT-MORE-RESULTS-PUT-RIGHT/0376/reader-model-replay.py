from pathlib import Path
import sys,json,importlib.util,hashlib,copy
p=Path(sys.argv[1]).resolve();spec=importlib.util.spec_from_file_location('replay',p/'replay-model.py');m=importlib.util.module_from_spec(spec);sys.modules['replay']=m;spec.loader.exec_module(m)
for r in [json.loads(l) for l in (p/'reader/RESULTS.jsonl').read_text().splitlines()]:
 f=p/'reader'/ (r['name']+'.json'); d=json.loads(f.read_text());o=m.Meter(d);a=o.run();result=m.show(a);actual=[o.W,o.C]; assert result==r['result'] and actual==r['paid'],(r['name'],result,r['result'],actual,r['paid'])
 print(json.dumps(dict(name=r['name'],result=result,paid=actual,match=True),ensure_ascii=False))
# Plant a single branch redirect on the in-memory model only.
program=json.loads((p/'PROGRAM.json').read_text());pool=json.loads((p/'LITERAL-POOL.json').read_text());rows=[json.loads(l) for l in (p/'VISITOR-INPUTS.jsonl').read_text().splitlines()]
if p.name=='0372':
 r=next(r for r in rows if r['key']=='false-end-label'); op=program['definitions']['endProof']['sites']['s000'];op[3][0][1]=op[3][1][1]
 q=m.one(r,program,pool);assert q['claim']==2
else:
 r=next(r for r in rows if r['key']=='review-guard-0'); op=program['definitions']['triScan']['sites']['q33'];op[3][0][1]=op[3][1][1];op[3][2][1]=op[3][1][1]
 q=m.one(r,program,pool);assert q['claim']==0,q
print(json.dumps(dict(plant=q,expect_false_accept=True),ensure_ascii=False))
