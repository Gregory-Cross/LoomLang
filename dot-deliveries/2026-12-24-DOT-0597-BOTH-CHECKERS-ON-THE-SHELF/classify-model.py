"""Aggregate scope categories from bound sealed references. No per-case private rows."""
import json,lzma,pathlib,collections,sys
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);p=T/'compiler/m2/editions'
e3={ (x['name'],o):'active' if a['ending'] in ('return','cut work','cut construction','stop commit','stop hold','stop before-quote','failure') else 'other' for x in map(json.loads,(p/'E3/tests/expected.jsonl').open()) for o,a in x['answers'].items()}
e4={}
with lzma.open(p/'E4/tests/records.jsonl.xz','rt',encoding='utf-8',newline='\n') as f:
 for l in f:
  n,o,t=json.loads(l);e4[n,o]='other' if not t or json.loads(t.split('\n',1)[0]).get('kind')=='pre-entry' else 'active'
summary={}
for ed,expected in [(3,e3),(4,e4)]:
 xs=[json.loads(l) for f in q.glob(f'model-{ed}-*.jsonl') for l in f.open()]
 a=collections.Counter((expected[(x['name'],o)],o,x.get(o,{}).get('status',x.get('status'))) for x in xs for o in ('ordinary','linked-exact'))
 summary[str(ed)]={'docs':len(xs),'classes':[{'scope':k[0],'observer':k[1],'status':k[2],'count':v} for k,v in sorted(a.items())]}
print(json.dumps(summary,indent=2))
