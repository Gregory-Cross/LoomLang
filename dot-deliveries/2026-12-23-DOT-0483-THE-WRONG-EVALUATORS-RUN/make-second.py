import pathlib,sys,json,hashlib,subprocess
from candidates import generate
out=pathlib.Path(__file__).parent/'second'
def sha(b):return hashlib.sha256(b).hexdigest()
result=[]
for doc,value,pair in generate():
 name=doc['start'];raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode();f=out/'documents'/f'{name}.json';f.write_bytes(raw)
 answers={}
 for o in ['ordinary','linked-exact']:
  p=subprocess.run([sys.argv[1],doc['batch']+'/'+name,o,'program-stdin',str(len(raw)-1)],input=raw[:-1],capture_output=True,timeout=20)
  assert p.returncode==0 and p.stdout.endswith(b'\n') and not p.stderr
  rows=[json.loads(x) for x in p.stdout.decode().split('\n')[:-1]]
  assert rows[-1]['projection']['result']==value
  assert next(r for r in reversed(rows) if r.get('kind')=='private-event')['settled']==[1000-pair[0],1000-pair[1]]
  answers[o]={'exit':0,'bytes':len(p.stdout),'sha256':sha(p.stdout),'result':value,'total_paid':pair}
 result.append(dict(name=name,document=sha(raw),answers=answers))
(out/'expected.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in result))
