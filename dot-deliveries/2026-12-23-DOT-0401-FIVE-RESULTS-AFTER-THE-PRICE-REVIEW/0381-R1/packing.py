import pathlib,sys,json,gzip,base64,hashlib,resource
from panel import draw,oracle
sys.path.insert(0,str(pathlib.Path('../0389-R1').resolve()))
from model_r1 import Model,Cut,start
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
def graph(n,bit):
 pool={'zero':0,'one':1,'shift':n,'mask':(1<<n)-1,'power':1<<n}
 s={};i=0
 def P(*x):
  nonlocal i
  k='s'+str(i);i+=1;s[k]=list(x);return k
 def L(name):return P('local','main.'+name)
 def N(k):return P('literal',k)
 def get(a,k):return P('get',a,N(k))
 def prim(op,a,b):return P('prim',op,[a,b])
 def let(init,body):
  k=P('placeholder');value=body(k);s[k]=['let',init,value];return k
 x=get(L('v'),'zero');y=get(L('v'),'one')
 z=prim('or'if bit else'add',x,prim('shl'if bit else'mul',y,N('shift'if bit else'power')))
 if bit:root=let(z,lambda k:P('tuple',[prim('and',L(k),N('mask')),prim('shr',L(k),N('shift'))]))
 else:root=let(prim('divmod',z,N('power')),lambda k:P('tuple',[get(L(k),'one'),get(L(k),'zero')]))
 # Remove unreferenced literals; no duplicate value labels in pool.
 used={a[1]for a in s.values()if a[0]=='literal'}
 pool={k:v for k,v in pool.items()if k in used}
 return dict(program=dict(entry='main',definitions={'main':dict(parameters=['v'],root=root,sites=s)}),pool=pool,declarations=[],builtin_pool=[])
def eval_(d,v,mode):
 m=Model(d);m.tariff=mode.removesuffix('-half');m.half_short=mode.endswith('-half')
 r=m.run(v);assert r==tuple(v)
 return dict(W=m.W,C=m.C,E=m.E,result=r,rows=dict(m.rows))
def main():
 p=pathlib.Path('.');ix=json.load(open(p/'ARCHIVE.json'));b=gzip.decompress(base64.b64decode(b''.join((p/x).read_bytes().strip()for x in ix['parts'])));assert hashlib.sha256(b).hexdigest()==ix['sha256'];bank=base64.b64decode(json.loads(b)['panel.jsonl']);assert hashlib.sha256(bank).hexdigest()==ix['members']['panel.jsonl']['sha256'];old={(x['task'],x['i']):x for x in map(json.loads,bank.splitlines())}
 for t,i,n,v in draw():
  if t!=4:continue
  a=old[t,i];assert list(v)==a['v'];r=dict(i=i,n=n,v=v,old_full=a['arms']['full']['W'],old_none=a['arms']['none']['W'])
  for mode in ('old','reviewer','reviewer-half','tight','simple'):
   r[mode]={'direct':eval_(graph(n,True),v,mode),'arithmetic':eval_(graph(n,False),v,mode)}
  print(json.dumps(r,separators=(',',':')),flush=True)
if __name__=='__main__':main()
