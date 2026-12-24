"""Optional exact micro replay of pre-frozen hand row-XOR formula boundary."""
import json,hashlib,sys
from pathlib import Path
from measure import run
ROOT=Path(__file__).resolve().parent
def bits(x):return max(1,x.bit_length())
def doc_micro(arm,n):
 pool={str(i):i for i in range(max(2,n))}
 pool['empty']=['tuple',[]]
 x=(1<<n)-1;y=1<<(n-1)
 memo={('N',v):k for k,v in pool.items() if isinstance(v,int)}
 memo[('T',())]='empty'
 def intern(v):
  if isinstance(v,int):k=('N',v);raw=v
  else:
   k=('T',tuple(('N',i) if isinstance(i,int) else ('T',tuple(('N',j) for j in i)) for i in v))
   if not v:k=('T',())
   raw=['tuple',[intern(i) for i in v]]
  if k in memo:return memo[k]
  l='i'+str(len(pool));pool[l]=raw;memo[k]=l;return l
 if arm=='packed-e4':v=[x,y]
 else:v=[[int(x>>i&1) for i in range(n)],[int(y>>i&1) for i in range(n)]]
 inp=intern(v)
 sites={}
 def add(node):
  s='s'+str(len(sites));sites[s]=node;return s
 def indexed(p,i):
  a=add(['local','row.'+p]);b=add(['literal',str(i)]);return add(['get',a,b])
 if arm=='packed-e4':
  a=add(['local','row.a']);b=add(['local','row.b']);out=add(['prim','xor',[a,b]])
 else:
  outs=[]
  for i in range(n):
   a,b=indexed('a',i),indexed('b',i)
   if arm=='tuple-e3':
    cmp=add(['prim','compare',[a,b]])
    v0=add(['literal','1']);v1=add(['literal','0']);v2=add(['literal','1'])
    outs.append(add(['case_of',cmp,'order',[[0,v0],[1,v1],[2,v2]],None]))
   else:outs.append(add(['prim','xor',[a,b]]))
  out=add(['tuple',outs])
 defs={'row':{'parameters':['a','b'],'root':out,'sites':sites},'main':{'parameters':['p'],'root':'call','sites':{'call':['call','row',['a','b']],'a':['get','left','zero'],'b':['get','right','one'],'left':['local','main.p'],'right':['local','main.p'],'zero':['literal','0'],'one':['literal','1']}}}
 profile='a3b-pair' if arm=='tuple-e3' else 'a4-pair'
 return {'batch':'dot592micro','start':f'{arm}-{n}','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':inp},'offered':['h'],'builtin_pool':[],'grant':{'W':10**15,'C':10**15},'declarations':[],'program':{'entry':'main','definitions':defs},'selection':['main','call',1]}
def forecast(arm,n):
 B=sum(bits(i) for i in range(n))
 if arm=='tuple-e3':return [35*n+2*B+1+12,3*n+1]
 if arm=='tuple-e4':return [31*n+2*B+1+12,2*n+1]
 x=(1<<n)-1;y=1<<(n-1)
 return [4*n+4*bits(4*n+4)+3+12,bits(x^y)]
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  h=hashlib.sha256()
  for n in (1,2,4,8,16,32,64,128):
   for arm in ('tuple-e3','tuple-e4','packed-e4'):
    d=doc_micro(arm,n);h.update(json.dumps(d,separators=(',',':')).encode()+b'\n')
  print(h.hexdigest());sys.exit()
 with (ROOT/'MICRO-RESULTS.jsonl').open('w') as f:
  for n in (1,2,4,8,16,32,64,128):
   for arm in ('tuple-e3','tuple-e4','packed-e4'):
    z=run(arm,doc_micro(arm,n),None);pred=forecast(arm,n);z.update(n=n,forecast=pred,price_match=z['complete'] and z['paid']==pred)
    f.write(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
    print(n,arm,z['complete'],z['paid'],pred,z['price_match'],flush=True)
