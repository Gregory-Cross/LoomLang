import sys,json,hashlib,pathlib,collections,time
from measure import measure,ROOT
n=sys.argv[2]; arm=sys.argv[3]
oldfolder=next((ROOT/'inputs/examples').glob(n+'*'));name=oldfolder.name
old=json.loads((oldfolder/'program.json').read_text()); new=json.loads((ROOT/'delivery/programs'/(name+'.json')).read_text())
kind=next(r['kind']for r in json.loads((ROOT/'inputs/examples/catalogue.json').read_text())if r['name']==name)
data=[]
if arm=='shelf':
 for i,j in enumerate((1,2)): data.append({'id':i,'kind':'shelf','value':json.loads((oldfolder/f'input-{j}.json').read_text())})
else:
 data=[json.loads(l) for l in pathlib.Path(f'/tmp/loom-q0603/data/{n}-{arm}.jsonl').read_text().splitlines()]
if len(sys.argv)>4:data=data[int(sys.argv[4]):int(sys.argv[5])]
for inp in data:
 a=measure(old,kind,inp['value']);b=measure(new,kind,inp['value'])
 def trim(r):return {k:v for k,v in r.items()if k not in ('group','ending')}|{'end_sha256':hashlib.sha256(json.dumps(r['ending'],sort_keys=True,ensure_ascii=False).encode()).hexdigest(),'end_type':list(r['ending'])[0] if r['ending'] else None}
 ok=all(r['status']=='complete' and r['ending'] and 'stop' not in r['ending'] for r in (a,b))
 equivalent=ok and a['ending']==b['ending']
 o={'job':n,'id':inp['id'],'kind':inp['kind'],'arm':arm,'input_sha256':hashlib.sha256(json.dumps(inp['value'],sort_keys=True).encode()).hexdigest(),'a':trim(a),'b':trim(b),'equivalent':equivalent,'comparable':ok}
 print(json.dumps(o,separators=(',',':')),flush=True)
