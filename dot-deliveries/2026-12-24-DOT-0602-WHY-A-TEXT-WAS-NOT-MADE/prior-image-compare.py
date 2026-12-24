"""Compare independently derived image hashes with source-matched 0597 frozen ledger."""
import pathlib,sys,json,hashlib,glob
from judge import judge,read,evaluate
from report_writer import writer
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
for ed in (3,4):
 p=T/f'compiler/m2/editions/E{ed}/tests'
 if ed==3:docs=[(x.stem,x.read_bytes()) for x in sorted((p/'documents').glob('*.json'))]
 else:docs=list(zip([l.split('\t')[0] for l in (p/'SET.tsv').read_text().splitlines()[1:]],(l+b'\n' for l in (p/'starts.jsonl').read_bytes().split(b'\n')[:-1])))
 rows=[]
 for fp in q.glob(f'inputs/dot-deliveries/*0597*/logs/r2-{ed}-*.jsonl'):
  rows.extend(map(json.loads,fp.open()))
 for r in sorted(rows,key=lambda r:r['index']):
  i=r['index'];name,raw=docs[i];assert H(raw)==r['start_sha'] and name==r['name'],(i,name,r['name'])
  if r['status'] not in ('SOURCE_PLAN_NO','DIFFERENT'):continue
  out=dict(edition=ed,index=i,name=name,start_sha=r['start_sha'],compiler_sha=r.get('sha'),compiler_bytes=r.get('bytes'))
  try:
   b,j=writer(read(raw));out.update(ground_count=j['count'],writer_sha=H(b),writer_bytes=len(b),whole_equal=H(b)==r['sha'] and len(b)==r['bytes'])
  except Exception as e:out.update(writer_status='NO',reason=str(e)[:100])
  print(json.dumps(out),flush=True)
