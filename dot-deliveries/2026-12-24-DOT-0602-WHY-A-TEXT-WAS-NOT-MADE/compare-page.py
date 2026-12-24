import pathlib,sys,json,hashlib,lzma,csv,collections
from judge import judge,report_line
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);ed=int(sys.argv[3]);lo=int(sys.argv[4]);hi=int(sys.argv[5])
p=T/f'compiler/m2/editions/E{ed}/tests'
H=lambda b:hashlib.sha256(b).hexdigest()
if ed==3:
 docs=[(f.stem,f.read_bytes()) for f in sorted((p/'documents').glob('*.json'))];want={}
 for x in map(json.loads,(p/'expected.jsonl').open()):
  for o,v in x['answers'].items():
   e=v['ending'];kind='DOCUMENT' if e=='document error' else 'SCREEN' if e=='analysis as operand' else 'REPORT' if e=='report' else 'MULTI' if e.endswith(' grounds') else 'ACTIVE'
   want[x['name'],o]=(kind,int(e.split()[0]) if kind=='MULTI' else None,v.get('sha256'))
else:
 ns=[l.split('\t')[0] for l in (p/'SET.tsv').read_text().splitlines()[1:]]
 docs=list(zip(ns,(l+b'\n' for l in (p/'starts.jsonl').read_bytes().split(b'\n')[:-1])))
 # Empty record cannot distinguish DOCUMENT/MULTI/SCREEN from hash alone.
 # No compiler diagnostic or reference error suffix is part of sealed TSV.
 want={}
 with lzma.open(p/'records.jsonl.xz','rt',encoding='utf-8',newline='\n') as f:
  for l in f:
   n,o,t=json.loads(l);kind='EXIT2' if not t else 'REPORT' if json.loads(t.split('\n',1)[0]).get('kind')=='pre-entry' else 'ACTIVE'
   want[n,o]=(kind,None,H(t.encode()))
for i,(name,raw) in enumerate(docs[lo:hi],lo):
 for o in ('ordinary','linked-exact'):
  a=judge(raw,o);k,count,digest=want[name,o];got=a['kind'];r=dict(index=i,name=name,observer=o,start_sha=H(raw),expected=k,judge=got,expected_count=count,judge_count=a.get('count'))
  if got=='REPORT':r['report_sha']=H(report_line(raw,o,a));r['report_equal']=r['report_sha']==digest
  r['agreement']=(got==k or k=='EXIT2' and got in ('DOCUMENT','MULTI','SCREEN')) and (count is None or a.get('count')==count) and (got!='REPORT' or r['report_equal'])
  if not r['agreement']:r['reason']=a.get('reason')
  print(json.dumps(r),flush=True)
