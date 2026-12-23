"""Compare two arms and old-E3 native evidence. Standard library only."""
import argparse,copy,hashlib,json,pathlib,resource,subprocess,tempfile,time
from model_scope import Model
from model_last import Last
def reach(m):
 seen=set();todo=list(m.holders.values())
 while todo:
  v=todo.pop()
  if v in seen:continue
  seen.add(v);c,val=m.v[v]
  if val[0]=='tuple':todo.extend(val[1])
  elif val[0]=='case':todo.append(val[3])
 return sorted(x for x in seen if m.v[x][0])
class Audit:
 def __init__(self,d):super().__init__(d);self.roots=[]
 def event(self,*a,**kw):
  self.roots.append(reach(self));return super().event(*a,**kw)
class S(Audit,Model):pass
class R(Audit,Last):pass
def clean(e):
 return {k:([x for x in v if not isinstance(x,dict) or x.get('phase')!='LiveCheck'] if k=='fragments' else v) for k,v in e.items() if k not in ('V','after_commit_alive')}
def sim(cls,d,grant=None):
 d=copy.deepcopy(d)
 if grant:d['grant']=dict(zip('WCL',grant))
 model=cls(d);result=model.run();return model,result
CAP=8_000_001
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def render(v):
 if isinstance(v,int):return str(v)
 if len(v)==4 and v[0]=='case':return f'{v[1]}.{v[2]}({render(v[3])})'
 return '⟨'+','.join(map(render,v))+'⟩'
def native(exe,d,paid,value):
 q=copy.deepcopy(d);q['grant']={'W':paid[0],'C':paid[1]};q['context']['descriptors']['profile']='a3b-pair'
 b=(json.dumps(q,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 def h(b):return hashlib.sha256(b).hexdigest()
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as err:
  try:ex=subprocess.run([str(exe),q['batch']+'/'+q['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=f,stderr=err,preexec_fn=lim,timeout=12).returncode
  except subprocess.TimeoutExpired:ex=None
  f.seek(0);body=f.read(CAP);err.seek(0);diag=err.read(CAP)
 z={'exit':ex,'bytes':len(body),'stdout_sha256':h(body),'stderr':diag.decode(errors='replace'),'input_sha256':h(b),'match':False,'fault':'timeout' if ex is None else 'stream cap' if len(body)>=CAP or len(diag)>=CAP else 'signal' if ex<0 else None}
 if z['fault'] or ex or diag:return z
 try:
  rows=[json.loads(x) for x in body.splitlines()]
  es=[v for v in rows if v.get('kind')=='private-event'];p=[v['projection'] for v in rows if v.get('kind')=='public-projection'];assert len(p)==1
  total=[sum(r['event_debit'][i] for r in es) for i in (0,1)];wanted=value if isinstance(value,int) else render(value)
  z.update(total=total,result=p[0].get('result'),match=(total==paid and p[0].get('result')==wanted))
 except (TypeError,ValueError,KeyError,AssertionError) as e:z['parse_error']=str(e)
 return z
def main():
 ap=argparse.ArgumentParser();ap.add_argument('panel',type=pathlib.Path);ap.add_argument('--exe',type=pathlib.Path);ap.add_argument('--details',type=pathlib.Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 if a.exe:assert hashlib.sha256(a.exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 a.details.mkdir()
 for row in json.loads(a.panel.read_text()):
  start=time.monotonic();d=row['document'];m,s=sim(S,d);n,r=sim(R,d)
  equal=s['outcome']==r['outcome'] and s['value']==r['value'] and s['paid']==r['paid'] and list(map(clean,s['events']))==list(map(clean,r['events']))
  subset=len(m.roots)==len(n.roots) and all(set(a)<=set(b) for a,b in zip(n.roots,m.roots))
  after=all(a['after_commit_alive']<=b['after_commit_alive'] for a,b in zip(r['events'],s['events']) if 'after_commit_alive' in a and 'after_commit_alive' in b)
  bound=s['outcome']=='model-bound' or r['outcome']=='model-bound'
  reruns=[]
  if s['outcome']==r['outcome']=='return':
   for cls,z in [(S,s),(R,r)]:
    for delta in (0,-1):
     _,t=sim(cls,d,z['paid']+[max(0,z['peak']+delta)])
     reruns.append({'arm':cls.__name__,'L':z['peak']+delta,'outcome':t['outcome'],'match':(t['outcome']=='return' and t['value']==z['value'] and t['paid']==z['paid']) if delta==0 else t['outcome']=='live'})
  # Native is the older E3 profile, only price/result control, not evaluation of proposed L.
  actual=native(a.exe.resolve(),d,s['paid'],s['value']) if a.exe and row['name'][:2].isdigit() and s['outcome']=='return' else None
  detail={'S':s,'R':r,'Sroots':m.roots,'Rroots':n.roots,'Rbinding_deaths':n.deaths}
  (a.details/(row['name']+'.json')).write_text(json.dumps(detail,separators=(',',':'),ensure_ascii=False)+'\n')
  print(json.dumps({'name':row['name'],'description':row['description'],'guess':row['guess'],'scope':s['peak'],'last':r['peak'],'paid':s['paid'],'value':s['value'],'outcomes':[s['outcome'],r['outcome']],'events':len(s['events']),'nonlive_equal':equal,'root_subset':subset,'after_commit_dominates':after,'reruns':reruns,'model_bound':bound,'old_native':actual,'wall_s':round(time.monotonic()-start,5)},ensure_ascii=False,separators=(',',':')),flush=True)
if __name__=='__main__':main()
