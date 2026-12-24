import sys,pathlib,json,csv,hashlib,time
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);ed=int(sys.argv[3]);lo=int(sys.argv[4]);hi=int(sys.argv[5])
sys.path[:0]=[str(q/'delivery/independent'),str(T/'compiler/m2/machine')]
import a1_emit
from rule_reader import parse,bind_source,body_check
from invariants import local_shape,plans,diagnostics,unscreened
from rule_machine import Machine
H=lambda v:hashlib.sha256(v).hexdigest()
p=T/f'compiler/m2/editions/E{ed}/tests'
if ed==3:
 docs=[(x.stem,x.read_bytes()) for x in sorted((p/'documents').glob('*.json'))];want={(x['name'],o):v for x in map(json.loads,(p/'expected.jsonl').open()) for o,v in x['answers'].items()}
else:
 names=[l.split('\t')[0] for l in (p/'SET.tsv').read_text().splitlines()[1:]]
 docs=list(zip(names,(l+b'\n' for l in (p/'starts.jsonl').read_bytes().split(b'\n')[:-1])))
 want={(x['name'],x['observer']):x for x in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')}
active={x['index'] for f in q.glob(f'r2-{ed}-*.jsonl') for x in map(json.loads,f.open()) if x['status']=='EXACT' and not x.get('screened')}
for i,(name,raw) in enumerate(docs[lo:hi],lo):
 if i not in active:continue
 out={'index':i,'name':name,'start_sha':H(raw)};t=time.monotonic()
 try:
  d=json.loads(raw);c,_=a1_emit.emit(raw,'production');m=parse(c);bind_source(d,m);m['source_parameters']={n:z['parameters'] for n,z in d['program']['definitions'].items()};unscreened(m);local_shape(m,d);plans(m);body_check(m);diagnostics(m);ma=Machine(m,d,limit=50000);_,end,sample,_=ma.run()
  for o in ('ordinary','linked-exact'):
   b=ma.printer.render(o,end,sample);w=want[(name,o)]
   out[o]=dict(status='CAP' if len(b)>128*1024*1024 else 'EXACT' if int(w['exit'])==0 and H(b)==w['sha256'] and ('bytes' not in w or len(b)==int(w['bytes'])) else 'DIFFERENT',sha=H(b),bytes=len(b),lines=b.count(b'\n'))
   del b
 except Exception as e:out['status']='MODEL_NO';out['reason']=type(e).__name__+': '+str(e)[:100]
 out['seconds']=round(time.monotonic()-t,6);print(json.dumps(out),flush=True)
