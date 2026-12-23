import pathlib,json,sys,hashlib,subprocess
from candidates import start
out=pathlib.Path(__file__).parent/'second';cases=[]
p={'a':['tuple',['v']*8],'v':2};sites={'a':['local','d.p'],'r':['length','a']}
cases.append((77,start('length-eight',p,sites,'r'),8,[7,4]))
p={'a':2};sites={str(i):['local','d.p'] for i in range(8)};sites['r']=['tuple',[str(i) for i in range(8)]]
cases.append((78,start('tuple-eight',p,sites,'r'),'⟨2,2,2,2,2,2,2,2⟩',[34,9]))
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for n,doc,value,pair in cases:
 raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode();(out/'documents'/f"{doc['start']}.json").write_bytes(raw)
 answers={}
 for o in ['ordinary','linked-exact']:
  p=subprocess.run([sys.argv[1],doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw)-1)],input=raw[:-1],capture_output=True,timeout=20)
  assert p.returncode==0 and not p.stderr,(n,p.returncode)
  r=[json.loads(l) for l in p.stdout.decode().split('\n')[:-1]]
  assert r[-1]['projection']['result']==value
  assert next(z for z in reversed(r) if z.get('kind')=='private-event')['settled']==[1000-pair[0],1000-pair[1]]
  answers[o]={'exit':0,'bytes':len(p.stdout),'sha256':sha(p.stdout),'result':value,'total_paid':pair}
 rows.append(dict(name=doc['start'],document=sha(raw),answers=answers))
with (out/'expected.jsonl').open('a') as f:
 for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
print('2 exact page-derived boundary starts, 4 actual purchases matched values and prices')
