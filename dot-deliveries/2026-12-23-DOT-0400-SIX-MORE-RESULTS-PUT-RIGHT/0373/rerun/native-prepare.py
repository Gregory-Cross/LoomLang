import pathlib,sys,json,resource,copy,hashlib
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from model import *
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
def load(f):return json.loads((P/f).read_text())
old=load('OLD-START.json');new=load('PROGRAM-E4.json');prime=load('CHECKER-PRIME.json');library=load('LIBRARY-R1.json');snf=load('CHECKER-SNF.json')
out=[]
for ed,d in ((3,old),(4,new)):
 for a,b in ((0,0),(0,1<<20),(1,0),(2,0),(4,0),(1,1024),(13,9),(1,1)):
  key=f'pell-mul-{a}-{b}-{ed}';x=wrap(d,'mul');m=Model(x);v=m.run((a,b));p=[m.W,m.C,m.E]
  for tag,grant in [('exact',p[:2])]+([('Wshort',[p[0]-1,p[1]]),('Cshort',[p[0],p[1]-1])] if a==13 and b==9 and p[1]>0 else []):
   row=start(x,(a,b),key+'-'+tag,ed,*grant);out.append(dict(key=row['start'],ed=ed,doc=row,want=show(v),cost=p,kind=tag))
for op,args in [('mul',(1,1024)),('mmul',(1,1,2)),('mmul',(7,1,5))]:
 x=wrap(prime,op);m=Model(x);v=m.run(args);row=start(x,args,'prime-'+op+'-'.join(map(str,args)),4,m.W,m.C);out.append(dict(key=row['start'],ed=4,doc=row,want=show(v),cost=[m.W,m.C,m.E],kind='exact'))
for op,args in [('ladder',(7,0,1)),('mul',(z(0),Case('zrow',0,())))]:
 x=wrap(library,op);m=Model(x);v=m.run(args);row=start(x,args,'library-'+op,4,m.W,m.C);out.append(dict(key=row['start'],ed=4,doc=row,want=show(v),cost=[m.W,m.C,m.E],kind='exact'))
for n,zero in [(5,False),(4,True)]:
 I=tuple(tuple(z(int(i==j))for j in range(n))for i in range(n));A=tuple(tuple(z(0)for j in range(n))for i in range(n)) if zero else I
 args=(n,n,A,A,I,I,I,I,A,tuple(z(0 if zero else 1)for _ in range(n-1)))
 m=Model(snf);v=m.run(args); row=start(snf,args,'snf-zero4' if zero else 'snf-identity5',4,m.W,m.C);out.append(dict(key=row['start'],ed=4,doc=row,want=show(v),cost=[m.W,m.C,m.E],kind='exact'))
# Old guard mutation: replacing z_isint body is in new model only, not native. Deliberately bypass actual guard and report changed result.
bad=copy.deepcopy(library);d=bad['program']['definitions']['z_isint'];d.clear();d.update(parameters=['x'],root='r',sites={'r':['literal','one']});x=wrap(bad,'mul')
m=Model(x);v=m.run((z(0),Case('zrow',0,())));print('guard-deletion-model',show(v),[m.W,m.C,m.E],file=sys.stderr)
(P/'rerun/native-plan.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n'for r in out))
for r in out:print(r['key'],r['cost'],r['want'])
