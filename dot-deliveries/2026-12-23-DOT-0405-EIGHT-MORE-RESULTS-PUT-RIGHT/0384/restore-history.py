"""Reverse exact original helper inlining only when reconstructed start equals recorded SHA."""
import pathlib,json,copy,hashlib,re,sys
from reference_run import run,sha
P=pathlib.Path(__file__).resolve().parent
import importlib.util
sp=importlib.util.spec_from_file_location('earlier',P/'original-suggest.py');O=importlib.util.module_from_spec(sp);sp.loader.exec_module(O)
logs={r['name']:r for r in map(json.loads,open(P/'RUN-R0.jsonl'))}
supp={r['name']:r for r in map(json.loads,open(P/'RUN-R1.jsonl'))}
def reconstruct(d,log):
 d=copy.deepcopy(d);defs=d['program']['definitions']
 for q in reversed(log['applied']):
  D=defs[q['def']];sites=D['sites'];f=defs[q['callee']];params=[q['callee']+'.'+p for p in f['parameters']];got={};visited=set();root=q['site'];assigned=[]
  def walk(a,b):
   t=f['sites'][a];u=sites[b];visited.add(b)
   if t[0]=='local':
    assert t[1]in params and u[0]in ('literal','local')
    assert t[1] not in got or got[t[1]]==u
    got[t[1]]=copy.deepcopy(u);return
   assert O.mapkids(t,lambda x:'*')==O.mapkids(u,lambda x:'*'),(q,t,u)
   for x,y in zip(O.kids(t),O.kids(u),strict=True):walk(x,y)
  walk(f['root'],root)
  assert all(x in got for x in params),(q,got)
  assert all(x==root or x.startswith('dot384_'+root+'_')for x in visited),(q,visited)
  for k in visited-{root}:del sites[k]
  assert re.fullmatch('s[0-9]+',root)
  args=['s'+str(int(root[1:])+i+1)for i in range(len(params))]
  assert all(x not in sites for x in args)
  sites[root]=['call',q['callee'],args]
  for x,p in zip(args,params):sites[x]=got[p]
  assert all(re.fullmatch('s[0-9]+',x)or x.startswith('dot384_')for x in sites)
  D['sites']={k:sites[k]for k in sorted(sites,key=lambda k:(0,int(k[1:]))if k.startswith('s')else(1,k))}
 return d
Odir=P/'R1-HISTORICAL-RESTORED';Odir.mkdir(exist_ok=True);rows=[]
for p in sorted((P/'actual-starts').glob('*.json')):
 b=p.read_bytes();log=logs[p.name];assert sha(b)==log['changed']['start_sha256'];d=json.loads(b)
 try:
  old=reconstruct(d,log);found=None
  # Exact historical formatting alternatives only; never run if SHA differs.
  for sorted_ in (False,True):
   for indent in (None,1,2,4):
    for ascii in (False,True):
     s=json.dumps(old,sort_keys=sorted_,indent=indent,ensure_ascii=ascii,separators=(',',':')if indent is None else None).encode()
     for end in (b'',b'\n'):
      if sha(s+end)==log['original']['start_sha256']:found=s+end
  if found is None:raise ValueError('reconstructed graph did not yield exact old raw SHA')
  # old rewritten output must also equal staged postimage; independent reverse+forward check.
  new,ls,kept=O.rewrite(old['program']);assert new==d['program']and kept==log['applied']
  (Odir/p.name).write_bytes(found)
  rows.append({'name':p.name,'exact':True,'sha256':sha(found),'bytes':len(found),'changed_sha256':sha(b),'forward_value_match':True})
 except Exception as ex:rows.append({'name':p.name,'exact':False,'status':'NOT RUN','reason':str(ex)})
(P/'R1-HISTORICAL-RESTORE.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n')
print('exact restored',sum(x['exact']for x in rows),'/',len(rows),flush=True)
for r in rows:
 if not r['exact']:print(r)
if '--replay' in sys.argv:
 results=[];E,L=sys.argv[1:3]
 for r in rows:
  if not r['exact']:continue
  k=r['name'];old=(Odir/k).read_bytes();new=(P/'actual-starts'/k).read_bytes();log=supp.get(k,logs[k])
  cap=64<<20 if k in supp else 8000001
  for arm,b in [('original',old),('changed',new)]:
   z=run(json.loads(b),E,L,raw=b,cap=cap);w=log[arm]
   results.append({'key':k,'arm':arm,'match':z['stdout_sha256']==w['sha256'] and z['stdout_bytes']==w['bytes'] and z['exit']==w['exit']and z['input_sha256']==w['start_sha256'],'actual':z,'expected':{i:w[i]for i in ('sha256','bytes','exit','start_sha256')}})
 (P/'R1-HISTORICAL-NATIVE.json').write_text(json.dumps(results,ensure_ascii=False,indent=1)+'\n')
 print('old native',sum(r['match']for r in results),len(results),flush=True)
