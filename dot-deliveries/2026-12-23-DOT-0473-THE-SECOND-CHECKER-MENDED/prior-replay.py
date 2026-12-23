from reproduce import *
import collections
R=next((I/'dot-deliveries').glob('*0468*'))
def module(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
newgen=module('prior_newgen',R/'newgen.py')
base,_=read('self')
# 0468 independent reader records grant 1,000,000 each; prior newgen replaces program, pool, names, profile and admissions.
base['grant']={'W':1000000,'C':1000000}
prior={x['id']:x for x in json.loads((R/'NEW-E3-R2-PANEL.json').read_text())}
m0=load(P);m1=load(D/'certify.py');rows=[]
for t,n,b,c,g,o,r in newgen.docs(base,a1_emit.written,a1_emit.emit):
 d=json.loads(b);p=prior[n];row=dict(id=n,doc_match=hashlib.sha256(b).hexdigest()==p['doc'],c_match=hashlib.sha256(c).hexdigest()==p['text'],good_match=hashlib.sha256(g).hexdigest()==p['good'],old=m0.check(d,c,digest(d)),new=m1.check(d,c,digest(d)))
 rows.append(row)
(D/'PRIOR-21.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
print(collections.Counter((x['doc_match'],x['c_match'],x['good_match'],x['old'][0],x['new'][0]) for x in rows))
