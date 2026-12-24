"""5000 frozen fresh valid-shaped starts, A/A/A trial. No actual evaluator qualification."""
import random,json,hashlib,collections,copy,sys,pathlib
import alive,count
class Build:
 def __init__(self):self.pool={};self.lookup={};self.defs={};self.priced=[]
 def val(self,v):
  # v is natural, ('t',...values), ('c', choice,count,tag,payload)
  row=v if type(v)==int else ['tuple',[self.val(x) for x in v[1:]]] if v[0]=='t' else ['case',*v[1:4],self.val(v[4])]
  key=json.dumps(row,separators=(',',':'))
  if key in self.lookup:return self.lookup[key]
  k='p'+str(len(self.pool));self.pool[k]=row;self.lookup[key]=k;return k
 def definition(self,n,ps,body,rules=None):
  sites={}
  def add(x,env):
   s='s'+str(len(sites));sites[s]=None;k=x[0]
   if k=='v':row=['local',env[x[1]]]
   elif k=='n':row=['literal',self.val(x[1])]
   elif k=='tuple':row=['tuple',[add(t,env) for t in x[1:]]]
   elif k=='case':row=['case','option',1,add(x[1],env)]
   elif k=='let':row=['let',add(x[2],env),add(x[3],env|{x[1]:n+'.'+s})]
   elif k=='branch':row=['case_of',add(x[1],env),'option',[[1,add(x[3],env|{x[2]:n+'.'+s+'.b0'})]],add(x[4],env)]
   elif k=='call':row=['call',x[1],[add(t,env) for t in x[2:]]]
   elif k=='length':row=['length',add(x[1],env)]
   elif k=='get':row=['get',add(x[1],env),add(x[2],env)]
   else:row=['prim',k,[add(x[1],env),add(x[2],env)]]
   sites[s]=row
   if row[0] not in ('let','case_of'):self.priced.append([n,s,1])
   return s
  if rules:
   a=add(body,{'v':n+'.r0.v','w':n+'.r0.w'});b=add(('v','z'),{'z':n+'.r1.z'});self.defs[n]=dict(parameters=ps,sites=sites,rules=[dict(patterns=[['con','option',1,[['var','v']]],['var','w']],body=a),dict(patterns=[['var','a'],['var','z']],body=b)])
  else:self.defs[n]=dict(parameters=ps,root=add(body,{p:n+'.'+p for p in ps}),sites=sites)
 def doc(self,i,v):
  x=self.val(v);empty=self.val(('t',));none=self.val(('c','option',2,0,('t',)))
  return dict(batch='memory-r3',start=str(i),context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a4-live'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=self.pool,admissions={'h':x},offered=['h'],builtin_pool=[empty,none],grant={'W':10**12,'C':1000000,'L':1000000},declarations=[],program=dict(entry='main',definitions=self.defs),selection=self.priced[0])
def draw(i):
 r=random.Random(563000+i);family=i%10;B=Build();x=('v','x');u=('tuple',x);v=r.randrange(1,10000);k=r.randrange(1,8);lit=lambda z:('n',z)
 if family==0:
  body=('let','a',('tuple',x,x),('tuple',('v','a'),('v','a')))
  for j in range(k):body=('let','t'+str(j),body,('tuple',('v','t'+str(j)),('v','t'+str(j))))
 elif family==1:
  body=x
  for j in range(k):body=('get',('tuple',body,u),lit(r.randrange(2)))
 elif family==2:
  B.definition('helper',['y'],('add',('v','y'),lit(r.randrange(1,10))));body=('call','helper',x)
  for j in range(k):body=('let','unused'+str(j),u,body)
 elif family==3:
  B.definition('helper',['y'],('tuple',('v','y')));body=('tuple',('call','helper',x),('call','helper',x),u)
 elif family==4:
  body=('branch',('case',x),'p',('tuple',('v','p'),('v','p')),lit(0))
  for j in range(k):body=('let','held'+str(j),('case',x),body)
 elif family==5:
  for _ in range(k):v=('c','option',2,1,v)
  B.definition('go',['in','carry'],('call','go',('v','v'),('tuple',('v','w' if i%2 else 'v'))),rules=True);body=('call','go',x,x)
 elif family==6:
  # Retained formed dividend, divmod.zero creates 3-cell tuple and references old dividend.
  body=('let','t',('add',x,lit(1)),('tuple',('divmod',('v','t'),lit(0)),('v','t')))
 elif family==7:
  # Exact far shift controls: zero left, positive left certified or affordable work but no C/L.
  v=0 if i%3==0 else r.randrange(1,9);y=1<<r.choice([8,64,80]);body=(r.choice(['shl','shr']),x,lit(y))
 elif family==8:
  body=('tuple',('divmod',x,lit(r.randrange(1,129))),('mul',x,lit(r.randrange(1,129))),('and',x,lit(r.randrange(1,128))),('or',x,lit(1)),('xor',x,lit(2)))
 else:body=('tuple',('case',x),u,('length',u))
 B.definition('main',['x'],body);d=B.doc(i,v)
 if family==7:
  # No enormous result formation: for positive shl every such start has tiny C.
  d['grant']['W']=1<<100 if i%2 else 100;d['grant']['C']=0 if body[0]=='shl' and v!=0 else 20;d['grant']['L']=r.choice([1,2,5,20])
 else:
  trial=count.Count(d).run();peak=trial.peak;paid=trial.paid.copy();d['grant']['L']=[max(peak,1)+3,peak,max(0,peak-1),r.randrange(peak+1)][i%4]
  if i%11==0:d['grant']['W']=max(0,paid[0]-1)
  if i%13==0:d['grant']['C']=max(0,paid[1]-1)
  if family==9:
   # Root tuple or inner event; every phase named, sometimes check/earlier refusal wins.
   d['context']['schedule']=dict(selection=['main',d['program']['definitions']['main']['root'],1],after=['before-quote','hold','commit'][i%3],cause='test-stop')
   if i%5==0:d['grant']['L']=1000
   if i%7==0:d['grant']['W']=10**9;d['grant']['C']=10**6
 return d
if __name__=='__main__':
 out=pathlib.Path(sys.argv[1]);c=collections.Counter();errors=[];dig=hashlib.sha256()
 for i in range(5000):
  d=draw(i);b=json.dumps(d,sort_keys=True,separators=(',',':')).encode();dig.update(hashlib.sha256(b).digest())
  try:a=alive.Run(d).run();z=count.Count(d).run();c[i%10,'cases']+=1;c[i%10,'checks']+=len(z.checks);eq=a.events==z.events and a.largest==z.peak and a.paid==z.paid and a.end==z.end;c[i%10,'exact' if eq else 'difference']+=1
  except Exception as e:c[i%10,'unknown']+=1;errors.append((i,type(e).__name__,str(e)[:80]));continue
  if not eq:errors.append((i,'difference','events' if a.events!=z.events else 'peak' if a.largest!=z.peak else 'paid' if a.paid!=z.paid else 'end'))
 print('panel SHA',dig.hexdigest(),'counts',repr(sorted(c.items())),'differences',len(errors));(out/'DIFFERENCES.json').write_text(json.dumps(errors,indent=2)+'\n')
