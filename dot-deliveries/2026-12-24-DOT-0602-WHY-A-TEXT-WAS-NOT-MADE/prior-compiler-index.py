"""Exact-source bound previous compiler observation index (no emitter invocation)."""
import pathlib,sys,json,hashlib
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
for ed in (3,4):
 p=T/f'compiler/m2/editions/E{ed}/tests'
 if ed==3:docs=[(x.stem,x.read_bytes()) for x in sorted((p/'documents').glob('*.json'))]
 else:docs=list(zip([l.split('\t')[0] for l in (p/'SET.tsv').read_text().splitlines()[1:]],(l+b'\n' for l in (p/'starts.jsonl').read_bytes().split(b'\n')[:-1])))
 rows=[]
 for fp in q.glob(f'inputs/dot-deliveries/*0597*/logs/r2-{ed}-*.jsonl'):
  rows.extend(map(json.loads,fp.open()))
 assert sorted(r['index'] for r in rows)==list(range(len(docs)))
 for r in sorted(rows,key=lambda r:r['index']):
  i=r['index'];name,raw=docs[i];assert H(raw)==r['start_sha'] and name==r['name']
  label={'NO_TEXT':'NO_TEXT','DIFFERENT':'REPORT','SOURCE_PLAN_NO':'REPORT'}.get(r['status'],'ACTIVE' if r.get('prior_text') else 'SCREEN')
  out=dict(edition=ed,index=i,name=name,start_sha=r['start_sha'],observed_image=label,compiler_sha=r.get('sha'),compiler_bytes=r.get('bytes'))
  print(json.dumps(out))
