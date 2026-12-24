"""Independent reader evidence checker and packet builder. No evaluator runs."""
import json,hashlib,csv,re,sys
from pathlib import Path
Q=Path(__file__).resolve().parent
E=json.loads((Q/'EXPECTED.json').read_text());I=json.loads((Q/'TASK-INPUTS.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def value(pool,label,seen=None):
 v=pool[label]
 if type(v)is int:return v
 if v[0]=='tuple':return [value(pool,k) for k in v[1]]
 if v[0]=='natural':
  return sum(int(x)<<i for i,x in enumerate(v[2]))
 if v[0]=='case':return [v[1],v[3],value(pool,v[4])]
 raise ValueError(v)
def locate(d,t,i):
 # Frozen initial naming from independent participants; alternate revisions may be supplied explicitly.
 if (d/'first'/f'{t}-{i}.json').exists():
  p=d/'first'/f'{t}-{i}.json'
  candidates=[d/'responses'/f'{t}-{i}.json',d/'attempts'/f'{t}-{i}-attempt1.json']
  r=next((x for x in candidates if x.exists()),None)
  if r:return p,r
 p=d/f'{t}-input{i}-try1.json';r=d/f'{t}-input{i}-try1.response.json'
 if p.exists() and r.exists():return p,r
 p=d/f'{t}-initial-{i}.json';r=d/f'{t}-response-{i}.json'
 if not r.exists() and i==1:r=d/f'{t}-first-response.json'
 if p.exists() and r.exists():return p,r
 p=d/f'{t}-first-input{i}.json'
 for r in (d/f'{t}-first-input{i}-response.json',d/f'{t}-first-input{i}.response.json',d/f'{t}-input{i}-response.json',d/f'{t}-input{i}.response.json'):
  if p.exists() and r.exists():return p,r
 raise FileNotFoundError(f'{d.name} {t}/{i}')
def one(d,t,i,p,r):
 b=p.read_bytes();s=json.loads(b);v=json.loads(r.read_text());inputv=value(s['pool'],s['admissions'][s['offered'][0]])
 checks=dict(start_digest=v.get('start_sha256')==sha(b),start_bytes=v.get('start_bytes')==len(b),correct_input=inputv==I[t][i-1],profile=s['context']['descriptors']['profile']=='a4-pair',answer=v.get('result')==E[t][i-1],complete=v.get('complete') is True and v.get('exit')==0 and not v.get('reason') and not v.get('stop'),projection=v.get('report_kind')=='public-projection')
 return dict(reader=d.name,task=t,input=i,attempt=1,checks=checks,expected=E[t][i-1],actual=v.get('result'),source_sha256=sha(b),program_sha256=sha(canonical(s['program']).encode()),start_text=b.decode("utf-8"),response_text=r.read_text(),response=v,classification='E' if all(checks.values()) else 'REVIEW')
def build(ds,out):
 out.mkdir(parents=True,exist_ok=True);rows=[]
 for dn in ds:
  d=Q/dn;sub=[]
  for t in E:
   for i in (1,2):
    p,r=locate(d,t,i);sub.append(one(d,t,i,p,r))
  for t in E:
   a,b=[x for x in sub if x['task']==t]
   same=a['program_sha256']==b['program_sha256']
   for x in (a,b):x['checks']['same_program']=same;x['classification']='E' if all(x['checks'].values()) else 'REVIEW'
  # source+safe response bundled linewise; split under90k
  chunk=[];size=0;j=1
  for x in sub:
   l=json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n';n=len(l.encode());assert n<85000
   if size+n>85000:
    (out/f'{dn}-{j:02}.jsonl').write_text(''.join(chunk));j+=1;chunk=[];size=0
   chunk.append(l);size+=n
  (out/f'{dn}-{j:02}.jsonl').write_text(''.join(chunk))
  rows.extend(sub)
 with (out/'TABLE.tsv').open('w') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow('reader task input attempt class expected actual W C lines bytes seconds source_sha256 program_sha256 checks'.split())
  for x in rows:
   r=x['response'];w.writerow([x['reader'],x['task'],x['input'],x['attempt'],x['classification'],x['expected'],x['actual'],*r.get('paid',['-','-']),r.get('lines'),r.get('bytes'),r.get('seconds'),x['source_sha256'],x['program_sha256'],canonical(x['checks'])])
 for d in ds:
  sub=[r for r in rows if r['reader']==d];print(d,'inputs',len(sub),'all checks',sum(r['classification']=='E' for r in sub),'tasks',sum(all(x['classification']=='E' for x in sub if x['task']==t) for t in E))
 return rows
if __name__=='__main__':
 build(sys.argv[2:],Q/sys.argv[1])
