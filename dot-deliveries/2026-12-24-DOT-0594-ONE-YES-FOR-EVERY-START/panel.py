"""Compare canonical data only; never execute generated text."""
import sys,pathlib,json,hashlib,time,collections
q=pathlib.Path(sys.argv[1]);ed=int(sys.argv[2]);lo=int(sys.argv[3]);hi=int(sys.argv[4]);tree=q/'tree'
sys.path.insert(0,str(q/'delivery/independent'));sys.path.insert(0,str(tree/'compiler/m2/machine'))
import a1_emit
from canonical_writer import from_text
sha=lambda v:hashlib.sha256(v).hexdigest()
folder=tree/f'compiler/m2/editions/E{ed}/tests'
if ed==3:docs=[(p.stem,p.read_bytes()) for p in sorted((folder/'documents').glob('*.json'))]
else:
 names=[s.split('\t')[0] for s in (folder/'SET.tsv').read_text().splitlines()[1:]]
 docs=list(zip(names,(line+b'\n' for line in (folder/'starts.jsonl').read_bytes().split(b'\n')[:-1])))
# Do not print stored records, even parsed metadata. Log source and two
# output digests, lengths, equality, plan classification and timing only.
for n,(name,raw) in enumerate(docs[lo:hi],lo):
 t=time.monotonic();x=dict(index=n,name=name,source_sha=sha(raw))
 try:
  out,_=a1_emit.emit(raw,'production')
  if not out:raise ValueError('no text')
  x.update(text_sha=sha(out),text_bytes=len(out))
 except Exception as e:
  x.update(status='NO_TEXT',reason=type(e).__name__);print(json.dumps(x));continue
 try:
  doc=json.loads(raw);ours,plans=from_text(doc,out);x.update(status='EXACT' if out==ours else 'DIFFERENT',writer_sha=sha(ours),writer_bytes=len(ours),plan='YES',time=round(time.monotonic()-t,6))
  if out!=ours:
   # First difference position only; detailed private diagnosis off ledger.
   pos=next((i for i,(a,b) in enumerate(zip(out,ours)) if a!=b),min(len(out),len(ours)))
   x['offset']=pos
 except Exception as e:x.update(status='REFUSED',reason=type(e).__name__,check=str(e)[:140],time=round(time.monotonic()-t,6))
 print(json.dumps(x))
