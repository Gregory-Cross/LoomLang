import json, pathlib, hashlib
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
X=('v','x');V=lambda s:('v',s);N=lambda n:('n',n);T=lambda n,z=X:('tuple',*[z]*n)
def spec(f,n):
 B=Build();v=n; body=X; seq=[1]
 if f==1:pass
 elif f==2:body=T(n);seq=[1,n+2]
 elif f==3:body=('add',X,N(1));seq=[1,1+max(1,(n+1).bit_length())]
 elif f==4:body=('let','t',T(n),('tuple',V('t'),V('t')));seq=[1,n+2,n+5]
 elif f==5:body=('tuple',T(n),T(n));seq=[1,n+2,2*n+3,2*n+6]
 elif f==6:body=('let','a',T(n),X);seq=[1,n+2]
 elif f==7:body=('tuple',('let','a',T(n),X),T(n));seq=[1,n+2,n+2,n+5]
 elif f==8:body=('let','a',T(n),('tuple',X,T(n)));seq=[1,n+2,2*n+3,2*n+6]
 elif f==9:body=('branch',('case',T(n)),'p',('tuple',V('p'),V('p')),N(0));seq=[1,n+2,n+4,n+5]
 elif f in (10,11,12):
  B.definition('k',['y'],('tuple',))
  if f==10:body=('call','k',T(n));seq=[1,n+2,n+4,n+5]
  elif f==11:body=('let','a',T(n),('call','k',X));seq=[1,n+2,n+5,n+6]
  else:body=('tuple',T(n),('call','k',X));seq=[1,n+2,n+5,n+6,n+6]
 elif f==13:
  for _ in range(n):v=('c','option',2,1,v)
  B.definition('go',['in','carry'],('call','go',V('v'),('tuple',V('v'))),rules=True)
  body=('call','go',X,X);seq=[1,3,5]+[7]*(n-1)
 elif f==14:
  v=('c','option',2,1,n) if n%2 else ('c','option',2,0,('t',))
  body=('branch',X,'p',('tuple',V('p'),V('p')),T(n));seq=[1,4] if n%2 else [1,n+2]
 elif f==15:body=T(n);seq=[1] if n%2 else [1,n+2]
 B.definition('main',['x'],body);d=B.doc(f'f{f:02}-{n:02}',v);d['batch']='memory-proposed-633';m=max(seq);d['grant']['L']=m
 if f==15:
  root=d['program']['definitions']['main']['root'];d['context']['schedule']=dict(selection=['main',root,1],after='before-quote' if n%2 else 'hold',cause='test-stop')
 end='planned' if f==15 else 'return'
 if m==1:lessprev=0
 else:lessprev=max(seq[:seq.index(m)],default=0)
 return d,dict(id=d['start'],family=f,n=n,requests=seq,largest=m,first_max_check=seq.index(m)+1,one_less_largest=lessprev,one_less_end='live',at_limit_end=end,above_limit_end=end)
if __name__=='__main__':
 d=pathlib.Path(__file__).parent;cases=[];ans=[]
 for f in range(1,16):
  for n in range(1,11):
   doc,forecast=spec(f,n);cases.append(doc);ans.append(forecast)
 for ix in range(5):
  s=slice(ix*30,(ix+1)*30)
  for k,v in [('DOCS',cases[s]),('HAND',ans[s])]:
   (d/f'{k}-{ix+1:02}.json').write_text(json.dumps(v,separators=(',',':'))+'\n')
 chosen=[doc for doc,a in zip(cases,ans) if a['family'] in (9,11,12,13)]
 (d/'READER-DOCS.json').write_text(json.dumps(chosen,separators=(',',':'))+'\n')
