import importlib.util,sys,json,gzip,base64,copy,math,collections
from fractions import Fraction
from pathlib import Path
from checker import document,make_program,fields,offsets
P=Path(__file__).resolve().parent/'r1-runtime.py';sp=importlib.util.spec_from_file_location('r1_runtime',P);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
D=P.parent;enc=lambda d:m.enc(d)+b'\n'
fs=json.load(open(D/'CERTIFICATES.json'))+json.load(open(D/'PRICE-FAMILIES.json'))
families={(r['name'],r['degree'],r['claimdegree']):r for r in fs}
def old_log():
 a=json.load(open(D/'RUNS-BINDING.json'));z=b''.join(base64.b64decode((D/p).read_bytes())for p in a['chunks']);assert m.sha(z)==a['gzip_sha256'];b=gzip.decompress(z);assert m.sha(b)==a['sha256']and len(b)==a['bytes']
 return list(map(json.loads,b.splitlines()))
def rank(rows):
 a=[list(map(Fraction,r))for r in rows];n=len(a[0]);r=0
 for j in range(n):
  k=next((i for i in range(r,len(a))if a[i][j]),None)
  if k is None:continue
  a[r],a[k]=a[k],a[r];v=a[r][j];a[r]=[x/v for x in a[r]]
  for i in range(len(a)):
   if i!=r and a[i][j]:
    v=a[i][j];a[i]=[x-v*y for x,y in zip(a[i],a[r])]
  r+=1
 return r
def guards(f):
 g,_,eq=make_program(f);d=g['definitions']['main'];s=d['sites'];k=d['root'];gg=[]
 while True:
  q=s[k]
  if q[0]=='let':k=q[2];continue
  if q==['literal','n1']:break
  assert q[0]=='case_of'and q[2]=='order'and len(q[3])==1 and q[3][0][0]==1 and s[q[4]]==['literal','n0'],(k,q)
  gg.append(k);k=q[3][0][1]
 L=len(fields(f));dn=len(f['denominator_coeffs']);nr=len(f['rows']);qn=f['claimdegree']+1 if f['normalized']else 0
 assert len(gg)==1+L+3+dn+nr+qn,(f['name'],len(gg))
 # length, all kind checks, code & base, D, equations, Q.
 ds,ps,qs=offsets(f)
 out=[(gg[0],'length',L)]
 j=1+L
 for i in range(3):out.append((gg[j+i],'header',i))
 j+=3
 for i in range(dn):out.append((gg[j+i],'denominator',ds+2*i))
 j+=dn+nr
 for i in range(qn):out.append((gg[j+i],'Q',qs+2*i))
 return out,g
def plan():
 archive=old_log();panel=json.load(open(D/'PANEL.json'));assert len(archive)==len(panel)==296
 rows=[];models=[];mutants=[];maths=[]
 def add(f,v,key,cohort,expect,grant=None,stored=None):
  d=document(f,v,key,grant);raw=enc(d)
  if stored:assert m.sha(raw)==stored['input_sha256'],key
  item=dict(key=key,cohort=cohort,family=[f['name'],f['degree'],f['claimdegree']],values=v,grant=d['grant'],expect=expect,input_sha256=m.sha(raw),input_bytes=len(raw))
  rows.append(item)
  return d
 for t,a in zip(panel,archive,strict=True):
  assert t['start']==a['start'];f=families[t['family'],t['degree'],t['claimdegree']]
  want=dict(result=a['result'],paid=a['paid'],events=a['commits'],raw_stdout_sha256=a['output_sha256'])
  d=add(f,t['values'],t['start'],'old',want,stored=a)
  x=m.modeled(d);ok=x['status']=='RETURN' and x['result']==a['result']and [x['W'],x['C']]==a['paid']and x['E']==a['commits']
  models.append(dict(key=t['start'],cohort='old',got=x,match=ok))
 # Original supplement inputs reconstruct from exact original script, no actual run of generator.
 sup=list(map(json.loads,(D/'SUPPLEMENT.jsonl').open()));assert len(sup)==11
 v=[]
 for f in fs[:8]:
  a=fields(f);ds,ps,qs=offsets(f);a[ds:ps]=[0]*(ps-ds);v.append((f,a,'zeroD-'+f['name'],None,0))
 for i,(W,C,axis)in enumerate([(0,500000,'work'),(4706,500000,'work'),(5000000,234,'construction')]):
  v.append((fs[0],fields(fs[0]),'underfunded-'+str(i),{'W':W,'C':C},axis))
 for (f,a,key,grant,want),prior in zip(v,sup,strict=True):
  assert prior['start']==key
  expect=dict(paid=prior['paid'],raw_stdout_sha256=prior['stdout_sha256'])
  if want==0:expect['result']=0
  else:expect['stop_axis']=want
  d=add(f,a,key,'old-supplement',expect,grant,prior)
  if want==0:
   x=m.modeled(d);ok=x['status']=='RETURN'and x['result']==0 and [x['W'],x['C']]==prior['paid'];models.append(dict(key=key,cohort='old-supplement',got=x,match=ok))
  else:models.append(dict(key=key,cohort='old-supplement',status='NOT RUN',reason='full-funded model does not implement grant cuts'))
 for f in fs:
  a=f['coefficients'];r=f['rows']
  rr=rank([x['weights']for x in r]);assert rr==len(a)
  assert all(sum(x*y for x,y in zip(q['weights'],a,strict=True))==q['rhs']for q in r)
  gg,g=guards(f);base=f'{f["name"]}-d{f["degree"]}-q{f["claimdegree"]}'
  # Check generator outputs against bound exact program object.
  saved=json.load(open(D/('checker-'+base+'.json')))
  assert g==saved,(base,saved.keys())
  maths.append(dict(family=base,rank=rr,unknowns=len(a),rows=len(r),all_coefficients_exact=True,guard_count=len(gg)))
  for site,kind,i in gg:
   vals=fields(f)
   if kind=='length':vals.append(0)
   else:vals[i]+=1
   key='r1-'+base+'-'+kind+'-'+str(i);d=document(f,vals,key)
   x=m.modeled(d);ok=x['status']=='RETURN'and x['result']==0
   expect=dict(result=0,paid=[x['W'],x['C']],events=x['E'])if x['status']=='RETURN'else dict(result=0)
   add(f,vals,key,'new-guard',expect)
   models.append(dict(key=key,cohort='new-guard',kind=kind,got=x,match=ok))
   y=m.modeled(d,('main',site,1));killed=ok and y['status']=='RETURN'and y['result']==1 and y['changed']>0
   mutants.append(dict(key=key,kind=kind,site=site,got=y,killed=killed))
  _,ps,_=offsets(f)
  for i in range(len(a)):
   vals=fields(f);vals[ps+2*i]+=1;key='r1-'+base+'-P-'+str(i);d=document(f,vals,key)
   x=m.modeled(d);ok=x['status']=='RETURN'and x['result']==0
   add(f,vals,key,'new-numerator',dict(result=0,paid=[x['W'],x['C']],events=x['E']))
   models.append(dict(key=key,cohort='new-numerator',got=x,match=ok))
  print(base,len(gg),rr,flush=True)
 assert all(sum((-1)**k*math.comb(0,k)for k in range(min(h,0)+1))==1 for h in range(7))
 (D/'R1-MATH-CHECK.json').write_bytes(enc(dict(rank=maths,N0_partial=[1]*7)))
 (D/'R1-MODEL-REPLAY.jsonl').write_bytes(b''.join(enc(r)for r in models))
 (D/'R1-GUARDS.jsonl').write_bytes(b''.join(enc(r)for r in mutants))
 (D/'R1-NATIVE-PLAN.jsonl').write_bytes(b''.join(enc(r)for r in rows))
 print('model',len(models),sum(r.get('match',False)for r in models),'guard mutants',len(mutants),sum(r['killed']for r in mutants),'native plans',len(rows),flush=True)
def native():
 assert m.sha((m.R/'workshop-base356/build/evaluator').read_bytes())==json.load(open(D/'R1-BINARY-BINDINGS.json'))['binary']
 rows=list(map(json.loads,(D/'R1-NATIVE-PLAN.jsonl').open()));rows.sort(key=lambda r:not r['cohort'].startswith('new'))
 with (D/'R1-NATIVE-REPLAY.jsonl').open('x',buffering=1)as f:
  for r in rows:
   d=document(families[tuple(r['family'])],r['values'],r['key'],r['grant']);raw=enc(d);assert m.sha(raw)==r['input_sha256']and len(raw)==r['input_bytes']
   a=m.native(d,raw,cap=8000000,seconds=12)
   w=r['expect'];ok=a['status']=='EXIT'and a['exit']==0 and a['stderr_bytes']==0 and not a['parse_error']and a['pre']==0
   if 'result'in w:ok=ok and a.get('result')==w['result']
   else:ok=ok and (a.get('projection')or{}).get('stop',{}).get('axis')==w['stop_axis']
   ok=ok and a.get('paid')==w['paid']
   if 'events'in w:ok=ok and a.get('events')==w['events']
   if 'raw_stdout_sha256'in w:ok=ok and a['stdout_sha256']==w['raw_stdout_sha256']
   a.update(key=r['key'],cohort=r['cohort'],match=bool(ok),expected=w)
   f.write(enc(a).decode());print(r['key'],ok,a['fault'],flush=True)
if __name__=='__main__':plan()if sys.argv[1]=='plan'else native()
