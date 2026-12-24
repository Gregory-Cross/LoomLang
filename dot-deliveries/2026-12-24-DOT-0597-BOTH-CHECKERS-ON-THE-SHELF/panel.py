import sys,pathlib,json,hashlib,time,collections
q=pathlib.Path(sys.argv[1]);tree=pathlib.Path(sys.argv[2]);ed=int(sys.argv[3]);lo=int(sys.argv[4]);hi=int(sys.argv[5])
sys.path[:0]=[str(q/'delivery/independent'),str(tree/'compiler/m2/machine')]
import a1_emit
from source_plan import build,presentation_order
from canonical_writer import write,from_text
from rule_reader import parse
H=lambda v:hashlib.sha256(v).hexdigest()
folder=tree/f'compiler/m2/editions/E{ed}/tests'
if ed==3:docs=[(p.stem,p.read_bytes()) for p in sorted((folder/'documents').glob('*.json'))]
else:docs=list(zip([s.split('\t')[0] for s in (folder/'SET.tsv').read_text().splitlines()[1:]],(line+b'\n' for line in (folder/'starts.jsonl').read_bytes().split(b'\n')[:-1])))
for n,(name,raw) in enumerate(docs[lo:hi],lo):
 t=time.monotonic();r=dict(index=n,name=name,start_sha=H(raw))
 try:c,_=a1_emit.emit(raw,'production')
 except Exception as e:r.update(status='NO_TEXT',reason=type(e).__name__);print(json.dumps(r));continue
 if not c:r.update(status='NO_TEXT');print(json.dumps(r));continue
 r.update(bytes=len(c),sha=H(c))
 try:
  m=build(json.loads(raw),screened=True);r['screened']=bool(m.get('screen'));direct=write(m);r['direct_equal']=direct==c
  rebuilt=write(presentation_order(c,m));r.update(status='EXACT' if rebuilt==c else 'DIFFERENT',writer_sha=H(rebuilt),writer_bytes=len(rebuilt))
  if rebuilt!=c:r['offset']=next((i for i,(a,b) in enumerate(zip(c,rebuilt)) if a!=b),min(len(c),len(rebuilt)))
 except Exception as e:r.update(status='SOURCE_PLAN_NO',reason=str(e)[:120])
 try:a,_=from_text(json.loads(raw),c);r['prior_text']=a==c
 except Exception:r['prior_text']=False
 r['seconds']=round(time.monotonic()-t,6);print(json.dumps(r))
