import pathlib,sys,json,hashlib,collections,gzip,importlib.util,signal
P=pathlib.Path(__file__).resolve().parent
S=next((P.parent/'inputs/cloud-deliveries').glob('*/set'))
M=next((P.parent/'inputs/dot-deliveries').glob('*0406*'))
sys.path.insert(0,str(M))
import blind,corrected
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):return [json.loads(l) for l in p.read_bytes().splitlines()]
def evaluate(m,raw,o):
 signal.signal(signal.SIGALRM,lambda *_: (_ for _ in ()).throw(TimeoutError("2 seconds")))
 signal.alarm(2)
 try:return m.evaluate(raw,o)
 except Exception as ex:return 99,str(ex).encode()
 finally:signal.alarm(0)
def freeze():
 out=[]
 for r in rows(S/'expected.jsonl'):
  n=r['name'];raw=(S/'documents'/f'{n}.json').read_bytes();assert sha(raw)==r['document']
  for o in ('ordinary','linked-exact'):
   for m in (blind,corrected):
    rc,b=evaluate(m,raw,o)
    out.append(dict(name=n,observer=o,model=m.__name__,exit=rc,sha256=sha(b),bytes=len(b)))
 (P/'PREDICTED.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in out))
def compare():
 expected={r['name']:r for r in rows(S/'expected.jsonl')}
 recraw=gzip.decompress((S/'records.jsonl.gz').read_bytes());assert sha(recraw)==json.loads((S/'set.json').read_bytes())['files']['records.jsonl']
 rec={(n,o):s.encode() for n,o,s in map(json.loads,recraw.splitlines())}
 for n,r in expected.items():
  for o,e in r['answers'].items():
   if e['exit']==0:assert sha(rec[n,o])==e['sha256']
 c=collections.Counter();dif=[];out=[]
 for r in rows(P/'PREDICTED.jsonl'):
  n,o,model=r['name'],r['observer'],r['model'];raw=(S/'documents'/f'{n}.json').read_bytes();e=expected[n]['answers'][o]
  m={'blind':blind,'corrected':corrected}[model]
  rc,b=evaluate(m,raw,o)
  assert (rc,sha(b))==(r['exit'],r['sha256'])
  want=rec.get((n,o),b'');status='match' if (rc,b)==(e['exit'],want) else 'wrong-document-accepted' if rc==0 and e['exit']==2 else 'valid-or-reported-refused' if rc==2 and e['exit']==0 else 'model-incomplete' if rc==99 else 'record-difference'
  c[model,status,e['ending']]+=1
  row=dict(r,sealed_exit=e['exit'],sealed_sha256=sha(want),ending=e['ending'],status=status)
  out.append(row)
  if status!='match':
   a,b1=b.splitlines(),want.splitlines()
   i=next((i for i,(x,y) in enumerate(zip(a,b1)) if x!=y),min(len(a),len(b1)))
   x=a[i].decode(errors='replace') if i<len(a) else None;y=b1[i].decode(errors='replace') if i<len(b1) else None
   keys=[]
   if x and y:
    dx=json.loads(x);dy=json.loads(y);keys=[k for k in sorted(dx.keys()|dy.keys()) if dx.get(k)!=dy.get(k)]
   dif.append(dict(row,first_line=i+1,first_keys=keys,model_line=x,sealed_line=y,sealed_diagnostic=e.get('words')))
 (P/'RESULTS.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in out))
 (P/'DIFFERENCES.json').write_text(json.dumps(dif,ensure_ascii=False,indent=2))
 print(json.dumps([{ 'model':k[0],'status':k[1],'ending':k[2],'n':v} for k,v in sorted(c.items())],indent=2))
if __name__=='__main__':globals()[sys.argv[1]]()
