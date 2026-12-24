import hashlib,json,pathlib,re,sys,subprocess,random,copy
Q=pathlib.Path(__file__).resolve().parents[1]; I=Q/'inputs'; D=Q/'measurement'
raw=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False).encode()
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(p): return json.loads(p.read_bytes())
def item(kind):return next((I/'examples').glob(kind+'-*'))
def pooler(p):
 def val(k):
  v=p[k]
  if type(v)==int:return v
  if v[0]=='tuple':return tuple(map(val,v[1]))
  return ('case',v[1],v[2],v[3],val(v[4]))
 idx={val(k):k for k in p}
 def add(v):
  if v in idx:return idx[v]
  if type(v)==int:b=v
  elif v and v[0]=='case': b=['case',*v[1:4],add(v[4])]
  else:b=['tuple',[add(x) for x in v]]
  k='b'+str(len(p));assert k not in p;p[k]=b;idx[v]=k;return k
 return add
def construct08():
 d=load(item('08')/'program.json');src=next((I/'dot-deliveries').glob('*0572*'))/'e4/Generated/P08.lean'
 order=re.findall(r'def «definition_(\w+)» : Def :=',src.read_text()); assert order==['mul','mmul','pow','prod','rows','prime','check','power_demo','powbin']
 old=d['program']['definitions'];d['program']['definitions']={}
 put=pooler(d['pool'])
 for name in order:
  if name in ['prod','rows','prime','check','power_demo']:
   d['program']['definitions'][name]=old[name];continue
  a=int(re.search(r'def «definition_'+name+r'» : Def := ⟨"'+name+r'", (\d+),',src.read_text())[1])
  t=iter(re.findall(r'\s*(".*?"|\.\w+|[\d]+|[(),\[\]⟨⟩]|none|some)',re.search(r'def «body_'+name+r'» : Expr :=\n(.*?)\n\n',src.read_text(),re.S)[1]))
  # re.findall emits no whitespace; every token consumed.
  def pop(x=None):
   v=next(t);assert x is None or x==v,(x,v);return v
  def val():
   pop('(');pop('.nat');n=int(pop());pop(')');return n
  def pair():
   pop('⟨');a=pop()[1:-1];pop(',');b=pop();pop('⟩');return a,b
  sites={};pars=['p'+str(i) for i in range(a)]
  def expr(env):
   pop('(');op=pop();f,s=pair();assert f==name;s=s[1:-1]
   if op=='.loc': b=['local',env[int(pop())]]
   elif op=='.lit':b=['literal',put(val())]
   elif op=='.prim':
    p=pop()[1:];b=['prim',{'band':'and','bor':'or','bxor':'xor'}.get(p,p),[expr(env),expr(env)]]
   elif op=='.get':b=['get',expr(env),expr(env)]
   elif op=='.letIn':b=['let',expr(env),expr([name+'.'+s]+env)]
   elif op=='.call':
    i=int(pop());pop('[');arity=int(re.search(r'def «definition_'+order[i]+r'» : Def := ⟨"'+order[i]+r'", (\d+),',src.read_text())[1]);args=[]
    for j in range(arity):
     if j:pop(',')
     args.append(expr(env))
    pop(']');b=['call',order[i],args]
   elif op=='.caseOf':
    subject=expr(env);choice,c=pair();pop('[');arms=[]
    for j in range(int(c)):
     if j:pop(',')
     pop('(');k=int(pop());pop(',');z=expr([name+'.'+s+'.b'+str(j)]+env);pop(')');arms.append([k,z])
    pop(']');pop('none');b=['case_of',subject,choice,arms,None]
   else:raise ValueError(op)
   pop(')');assert s not in sites;sites[s]=b;return s
  root=expr([name+'.'+p for p in pars]);assert next(t,None) is None
  d['program']['definitions'][name]={'parameters':pars,'root':root,'sites':sites}
 return d
def construct07():
 d=load(item('06')/'program.json');d['program']={'entry':'main','definitions':{
 'main':{'parameters':['p'],'root':'a','sites':{'a':['let','a1','b'],'a1':['get','p1','i0'],'p1':['local','main.p'],'i0':['literal','zero'],'b':['let','b1','ask'],'b1':['get','p2','i1'],'p2':['local','main.p'],'i1':['literal','one'],'ask':['call','minus',['test','a4','b4']],'test':['prim','compare',['a3','b3']],'a3':['local','main.a'],'b3':['local','main.b'],'a4':['local','main.a'],'b4':['local','main.b']}},
 'minus':{'parameters':['o','a','b'],'rules':[{'patterns':[['con','order',1,[]],['var','a'],['var','b']],'body':'same'},{'patterns':[['con','order',2,[]],['var','a'],['var','b']],'body':'less'}],
 'sites':{'same':['literal','zero'],'less':['prim','sub',['m','n']],'m':['local','minus.r1.a'],'n':['local','minus.r1.b']}}}}
 return d
def struc(x):
 if type(x)==int and x>=0:return x
 if type(x)==list:return tuple(map(struc,x))
 if type(x)==dict and set(x)=={'case','number','payload'}:
  return ('case',x['case'],{'order':3,'truth':2,'option':2,'claim':3,'pcert':2}[x['case']],x['number'],struc(x['payload']))
 raise ValueError('shape')
def proof(p):
 if p=={'leaf':True}: return ('case','pcert',2,0,())
 return ('case','pcert',2,1,(p['g'],tuple((r['q'],r['k'],r['t'],proof(r['proof'])) for r in p['factors'])))
def adapt08(x):
 return (x['question']['n'],('case','claim',3,0,proof(x['evidence']['proof'])))
def make_start(template,v,ed,i,grant):
 t=copy.deepcopy(template);pool=t['pool'];root=pooler(pool)(v)
 doc={'batch':'cost','start':i,'context':{'admission':'shelf','admission_map':'shelf-map','build':'shelf-build','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair' if ed==4 else 'a3b-pair'},'export':'b','program':'cost-panel','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':grant,'declarations':t['declarations'],'program':t['program'],'selection':[t['program']['entry'],'entry',1],'builtin_pool':t['builtin_pool']}
 return raw(doc)
def factor(n):
 a=[];x=2
 while x*x<=n:
  k=0
  while n%x==0:k+=1;n//=x
  if k:a.append((x,k))
  x+=1
 if n>1:a.append((n,1))
 return a
def cert(n):
 if n==2:return {'leaf':True}
 fs=factor(n-1);g=next(g for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,k in fs))
 return {'g':g,'factors':[{'q':q,'k':k,'t':(n-1)//q,'proof':cert(q)} for q,k in fs]}
def size(v):
 if type(v)==int:return (1,max(1,v.bit_length()),0)
 if v and v[0]=='case':
  n,b,r=size(v[4]);return n+1,b,r+1
 z=list(map(size,v));return 1+sum(x[0] for x in z),max([1]+[x[1] for x in z]),len(v)+sum(x[2] for x in z)
def panel():
 rng=random.Random(577)
 for k in ['06','08']:
  for p in sorted(item(k).glob('input-*.json')):
   d=load(p);yield k,p.stem,adapt08(d['data']) if k=='08' else struc(d['data']),d['grant']
 for i,v in enumerate([[5,3],[3,5],[5,5],[5],5,[5,3,99],[],[{'case':'order','number':2,'payload':[]},3]]):
  yield '07','model-'+str(i),struc(v),{'W':1000,'C':200}
 for k in ['06','07']:
  for j in range(40):
   a=rng.randrange(256);b=rng.randrange(256)
   if j%4==0:a=(2*b if k=='06' else b)
   yield k,'fresh-'+str(j), (a,b),{'W':1000000,'C':1000000}
 primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43]
 generators=[(n,g) for n in primes[1:] for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,k in factor(n-1))]
 rng.shuffle(generators)
 for j in range(120):
  n,g=generators[j//3];p=cert(n);p['g']=g
  if j%3==0: pass
  elif j%3==1:
   r=p['factors'][-1];r['t']+=1+j//3
  if j%3==2:
   v=adapt08({'question':{'n':n},'evidence':{'proof':p}})
   m=j%4
   if m==0:v=(n,j,())
   elif m==1:v=(n,('case','claim',3,0,(42,j)))
   elif m==2:v=(n,('case','claim',3,0,('case','pcert',2,1,(n+100+j,()))))
   else:v=(n,('case','claim',3,0,('case','pcert',2,0,(1,j))))
  else:v=adapt08({'question':{'n':n},'evidence':{'proof':p}})
  yield '08','fresh-'+str(j),v,{'W':10000000,'C':10000000}
def run(p,k,i,ed,v,grant,obs):
 b=make_start(p,v,ed,k+'-'+i,grant);result={'program':k,'id':i,'edition':ed,'observer':obs,'input_size':size(v),'value_sha':sha(raw(v))}
 try:
  a=subprocess.run([str(Q.parents[0]/'q0575/work/eval4/evaluator'),'cost/'+k+'-'+i,obs,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12)
  result['exit']=a.returncode;result['bytes']=len(a.stdout)
  if len(a.stdout)>32*1024*1024:result['status']='cap';return result
  if a.returncode or a.stderr:result['status']='refused-or-fault';return result
  paid=[0,0];last={}
  for l in a.stdout.splitlines():
   last=json.loads(l);paid=last.get('committed_pair',paid)
  if last.get('kind')!='public-projection':result['status']='pre-entry-or-incomplete'
  else:
   end=last['projection'];result['status']='cut' if 'stop'in end else 'failure' if 'failure'in end else 'return' if 'result'in end else 'other';result['paid']=paid
  result['record_sha']=sha(a.stdout)
 except subprocess.TimeoutExpired:result['status']='timeout'
 return result
if __name__=='__main__':
 p06=load(item('06')/'program.json');p07=construct07();p08=construct08()
 if sys.argv[1]=='build':
  (D/'P08-reconstructed.json').write_bytes(raw(p08));(D/'P07-reconstructed.json').write_bytes(raw(p07));sys.exit(0)
 for j,(k,i,v,g) in enumerate(panel()):
  if not int(sys.argv[1])<=j<int(sys.argv[2]):continue
  for ed in ([4] if k=='08' else [3,4]):
   p={'06':p06,'07':p07,'08':p08}[k]
   for obs in ['ordinary','linked-exact']:
    print(json.dumps(run(p,k,i,ed,v,g,obs)),flush=True)
