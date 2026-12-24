import json, pathlib,sys
from model import metered
D=pathlib.Path(__file__).parent
def graph(n,k):
 c=[i%k for i in range(n)] if k else []
 return [n,k,[[int(a!=b and c[a]!=c[b]) for b in range(n)]for a in range(n)],c,list(range(k))]
def packed(x):
 if len(x)!=5:return x
 n,k,rows,c,q=x
 return [n,k,[sum(v<<j for j,v in enumerate(r)) if isinstance(r,list) else r for r in rows],c,q]
def doc(data,fmt,name,grant):
 p=json.loads((D/(fmt+'.json')).read_text());pool=p['pool']; memo={('n',v):s for s,v in pool.items()}
 def intern(x):
  if type(x) is int:key=('n',x);out=x
  else:
   ss=tuple(intern(v) for v in x);key=('t',ss);out=['tuple',list(ss)]
  if key not in memo:
   s='i'+str(len(pool));pool[s]=out;memo[key]=s
  return memo[key]
 label=intern(data);e=p['program']['entry'];site=p['program']['definitions'][e]['root']
 return dict(batch='colour',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':label},offered=['h'],builtin_pool=p['builtin_pool'],grant=dict(zip(('W','C'),grant)),declarations=p['declarations'],program=p['program'],selection=[e,site,1])
def freeze():
 records=[]
 def add(name,x,code):
  for fmt in ('plain','packed'):
   data=packed(x) if fmt=='packed' else x
   result,price,events=metered(json.loads((D/(fmt+'.json')).read_text()),data)
   assert result==code,(name,fmt,result,code);records.append(dict(name=name,format=fmt,data=data,expected=code,price=price,events=events))
 for n in (0,3,5,8,12):add('size-'+str(n),graph(n,min(3,n)),1)
 x=graph(3,3);add('wrong-shape',x[:-1],2)
 x=graph(3,3);x[2][0][0]=1;add('self-loop',x,3)
 x=graph(3,3);x[2][0][1]=0;add('asymmetric',x,3)
 x=graph(3,3);x[3][0]=3;add('colour-range',x,4)
 x=graph(3,3);x[3][0]=1;add('monochromatic',x,4)
 x=graph(3,3);x[4][1]=0;add('duplicate',x,5)
 x=graph(3,3);x[2][0][1]=x[2][1][0]=0;add('clique-nonedge',x,5)
 x=graph(3,3);x[4][2]=3;add('clique-range',x,5)
 return {'records':records}
if __name__=='__main__':print(json.dumps(freeze(),separators=(',',':')))
