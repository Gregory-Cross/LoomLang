import pathlib,sys,json,hashlib,re
from judge import judge,read,evaluate
from report_writer import writer
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);ed=int(sys.argv[3]);lo=int(sys.argv[4]);hi=int(sys.argv[5])
sys.path[:0]=[str(q/'delivery/independent'),str(T/'compiler/m2/machine')]
from rule_reader import tokens,parts,string,atom
from source_plan import build,presentation_order
from canonical_writer import write
import a1_emit
H=lambda b:hashlib.sha256(b).hexdigest()
p=T/f'compiler/m2/editions/E{ed}/tests'
if ed==3:docs=[(x.stem,x.read_bytes()) for x in sorted((p/'documents').glob('*.json'))]
else:docs=list(zip([l.split('\t')[0] for l in (p/'SET.tsv').read_text().splitlines()[1:]],(l+b'\n' for l in (p/'starts.jsonl').read_bytes().split(b'\n')[:-1])))
for i,(name,raw) in enumerate(docs[lo:hi],lo):
 pred=judge(raw);r=dict(index=i,name=name,start_sha=H(raw),judge=pred['kind'],judge_count=pred.get('count'))
 try:c,_=a1_emit.emit(raw,'production')
 except Exception as e:r.update(image='NO_TEXT',compiler_reason=str(e)[:170]);print(json.dumps(r));continue
 if not c:r.update(image='NO_TEXT');print(json.dumps(r));continue
 r.update(text_sha=H(c),text_bytes=len(c))
 try:
  line=next(l for l in c.decode().splitlines() if l.startswith('static const image program='))
  fields=parts(tokens(line.split('=',1)[1][:-1]));assert len(fields)==31
  count=int(atom(fields[16]));r['image']='REPORT' if count else 'SCREEN' if atom(fields[28])!='NULL' else 'ACTIVE';r['static_count']=count
  if count:
   try:
    d=read(raw);b,j=writer(d);r['static_expected']=j['count'];r['report_text_equal']=b==c;r['report_writer_sha']=H(b)
    if b!=c:
     # isolate subject field only; rest byte comparison is exact
     c2=re.sub(rb'(static const image program=\{")[0-9a-f]{64}',rb'\g<1>SUBJECT',c);b2=re.sub(rb'(static const image program=\{")[0-9a-f]{64}',rb'\g<1>SUBJECT',b)
     r['equal_except_subject']=c2==b2
     r['offset']=next((i for i,(a,z) in enumerate(zip(c,b)) if a!=z),min(len(c),len(b)))
    if count==1:
     a,b2=parts(fields[24]);actual=json.loads(string(atom(a))+json.dumps(d['context']['program'],ensure_ascii=False)+string(atom(b2)))
     r['ground_equal']=j.get('report')==actual
    else:r['ground_equal']=j['count']==count
   except Exception as e:r['report_model_no']=str(e)[:100]
  else:
   # Scope: active-image source plan may be valid even if start document
   # faults are deferred; don't attempt to treat this as a start verdict.
   pass
 except Exception as e:r.update(image='IMAGE_UNCLASSIFIED',compiler_reason=str(e)[:100])
 print(json.dumps(r),flush=True)
