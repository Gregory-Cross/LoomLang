"""0359/0363 replays and exact named lost checks. Uses only complete bound serialized graphs and prior author serializers."""
from common import *
import importlib,ast
card=sys.argv[1];D=P/card;sys.path.insert(0,str(D));import checker as ck
# Source serializer format preserved (exact original program, not generic builder).
if card=='0363':import extension as ext

def start(x,key,prog='p'):
 if card=='0359':
  import fixtures
  return ck.document(fixtures.unpack(x),key,{'W':10**7,'C':10**7})
 return (ext.document if prog=='x'else ck.document)(ck.unpack(x),key,{'W':10**7,'C':10**7})
def sexpr(s):
 ts=re.findall(r'\d+|[()<>]',s);i=0
 def read():
  nonlocal i
  t=ts[i];i+=1
  if t=='(':
   a=[]
   while ts[i]!=')':a.append(read())
   i+=1;return a
  if t=='<':
   c=read();j=read();p=read();assert ts[i]=='>';i+=1;return {'case':[['option','order','truth','code'][c],j,p]}
  return int(t)
 x=read();assert i==len(ts);return x

def cases():
 panel=json.loads(archive(D,'PANEL.json'));pred={x['key']:x for x in map(json.loads,archive(D,'PREDICTIONS.jsonl').splitlines())}
 rows=[]
 for c in panel:
  r=pred[c['key']];out=r.get('out');out=show(Case(out[0],out[1],tuple(out[2]))) if card=='0359'and type(out)is list and len(out)==3 and type(out[0])is str else out
  if card=='0359'and type(out)is int:out=out
  rows.append(dict(key=c['key'],obj=c['input'],prog='p',expected_result=out,expected_W=r.get('W'),expected_C=r.get('C'),expected_E=r.get('E'),cohort='old-main',old_status=r.get('status','MODEL_RETURN')))
 if card=='0363':
  for label in ('EXTENSION','EXTRA'):
   for r in map(json.loads,(D/(label+'-PREDICTIONS.jsonl')).open()):
    rows.append(dict(key=r['key'],obj=r['input'],prog='x' if label=='EXTENSION'else'p',expected_result=r.get('out'),expected_W=r['W'],expected_C=r['C'],expected_E=r['E'],cohort='old-'+label,old_status=r.get('status','MODEL_RETURN')))
  for j,r in enumerate(json.load(open(D/'ADDED-TESTS.json'))):
   rows.append(dict(key='added-'+str(j),obj=sexpr(r['input']),prog=r['prog'],expected_result=r['real'][0],expected_W=r['real'][1],expected_C=r['real'][2],cohort='new',mutants=r['mutants']))
 else:
  for r in json.load(open(D/'EXTRA-REJECTS.json')):rows.append(dict(key=r['key'],obj=r['input'],prog='p',expected_result='refused',cohort='new',mutants=r['lost_checks']))
 return rows

def actual_result(x):
 if isinstance(x,str):return x
 if card=='0359' and isinstance(x,list):return show(Case(x[0],x[1],tuple(x[2])))
 return x

def accept(x):return isinstance(x,str) and x.startswith('planar.'if card=='0359'else'code.')

def run():
 rows=cases();out=D/'R1-MODEL-REPLAY.jsonl';assert not out.exists();nativeplan=[];M=[]
 with out.open('x',buffering=1) as f:
  for ix,r in enumerate(rows):
   d=start(r['obj'],r['key'],r['prog']);expected=r['expected_result'];a,m=modeled(d,trace=False,timeout_s=4)
   result=a.get('result');ok=(a['status']=='RETURN' and (not accept(result)if expected=='refused'else result==expected))
   if r['cohort']!='new'and r['old_status']!='MODEL_RETURN':ok=None
   if ok and 'expected_W'in r:ok=a['W']==r['expected_W']and a['C']==r['expected_C']and (r.get('expected_E',a['E'])==a['E'])
   a.update(key=r['key'],cohort=r['cohort'],prog=r['prog'],expected=expected,old_status=r.get('old_status'),agreement=ok);f.write(enc(a).decode())
   if ok and a['status']=='RETURN':nativeplan.append(dict(key=r['key'],obj=r['obj'],prog=r['prog'],expected=a,cohort=r['cohort']))
   if r['cohort']=='new':
    assert ok,(r,a)
    if card=='0359':
     for c in r['mutants']:
      name,site,arm=c.split(':')[0].split('/');subject=d['program']['definitions'][name]['sites'][site][1];v=TRUE if arm=='yes'else FALSE;z,_=modeled(d,(name,subject,'value',v));M.append(dict(key=r['key'],guard=c,mutant=z,killed=z['status']=='RETURN'and accept(z.get('result'))))
    else:
     for c,w in r['mutants'].items():
      n,s=c.split(':');z,_=modeled(d,(n,s,'value',TRUE));M.append(dict(key=r['key'],prog=r['prog'],guard=c,expected_mutant=w,mutant=z,killed=z['status']=='RETURN'and z.get('result')==w))
   if (ix+1)%25==0:print(card,'model',ix+1,'/',len(rows),flush=True)
 (D/'R1-ADDED-MUTATIONS.json').write_bytes(enc(M));(D/'R1-NATIVE-PLAN.jsonl').write_bytes(b''.join(enc(r)for r in nativeplan));print(card,'added mutants',len(M),'killed',sum(r['killed']for r in M),'plan',len(nativeplan),flush=True)

def nativeplan(only_new=False):
 rows=list(map(json.loads,(D/'R1-NATIVE-PLAN.jsonl').open()));f=D/('R1-ADDED-NATIVE.jsonl' if only_new else 'R1-NATIVE-REPLAY.jsonl');done=set();
 if not only_new and (D/'R1-ADDED-NATIVE.jsonl').exists():done.update((r['key'],r['cohort'])for r in map(json.loads,(D/'R1-ADDED-NATIVE.jsonl').open())if r['match'])
 if only_new:rows=[r for r in rows if r['cohort']=='new']
 if f.exists():done.update((r['key'],r['cohort'])for r in map(json.loads,f.open()))
 # added first; each previously complete model done exact; cap honest.
 with f.open('a',buffering=1) as o:
  for i,r in enumerate(sorted(rows,key=lambda r:r['cohort']!='new')):
   if (r['key'],r['cohort'])in done:continue
   d=start(r['obj'],r['key'],r['prog']);m=r['expected'];d['grant']={'W':m['W'],'C':m['C']};a=native(d);a.update(key=r['key'],cohort=r['cohort'],prog=r['prog'],match=a['status']=='RETURN' and all(a[k]==m[k]for k in ('W','C','E','result')));o.write(enc(a).decode());
   if (i+1)%20==0:print(card,'native',i+1,'/',len(rows),flush=True);time.sleep(.02)
 print(card,'native complete',len(rows),flush=True)
if __name__=='__main__':
 if sys.argv[2]=='model':run()
 else:
  # Serialize destination folder's two scheduling phases. All actual children still share native build.lock.
  with (P.parent/(card+'-native-run.lock')).open('ab')as l:
   fcntl.flock(l,fcntl.LOCK_EX);nativeplan(sys.argv[2]=='native-added');fcntl.flock(l,fcntl.LOCK_UN)
