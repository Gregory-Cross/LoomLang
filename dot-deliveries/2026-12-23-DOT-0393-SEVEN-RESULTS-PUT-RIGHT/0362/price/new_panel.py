"""Frozen 2000 drawn programs, not the old 10 fixed templates."""
import random,json,hashlib
from hand_source import Build,T,C,EMPTY,chain
CATS=['arithmetic','tuple-case','get-length','analysis','let','call','ruled','jump','non-tail','cuts']
def make(i):
 rng=random.Random(362000+i);kind=CATS[i%10];B=Build()
 def val(depth=1):
  n=rng.randrange(0,1<<rng.randrange(1,10))
  if depth and rng.random()<.38:
   if rng.randrange(2):return T(*(val(depth-1) for _ in range(rng.randrange(4))))
   return C(rng.randrange(2),val(depth-1))
  return n
 def expr(d,env,depth,allow=True,callable=False,force=None):
  def rec(allow=True):return expr(d,env,depth-1,allow,callable)
  if depth<=0 or force=='leaf':
   return B.loc(d,rng.choice(env)) if env and rng.randrange(2) else B.lit(d,val())
  choices=['prim','tuple','case','get','length','let']+(['analysis'] if allow else [])+(['call'] if callable else [])
  form=force or rng.choice(choices)
  if form=='prim':
   a=rec(False);return B.s(d,['prim',rng.choice(['add','sub','compare']),[a,a if rng.randrange(4)==0 else rec(False)]])
  if form=='tuple':return B.s(d,['tuple',[rec() for _ in range(rng.randrange(4))]])
  if form=='case':return B.s(d,['case','c',rng.randrange(2),rec()])
  if form=='get':return B.s(d,['get',rec(False),rec(False)])
  if form=='length':return B.s(d,['length',rec(False)])
  if form=='let':
   init=rec();B.n+=1;k='s'+str(B.n);body=expr(d,env+[d+'.'+k],depth-1,allow,callable);B.defs[d]['sites'][k]=['let',init,body];return k
  if form=='analysis':
   subj=rec();B.n+=1;k='s'+str(B.n);b0=expr(d,env+[d+'.'+k+'.b0'],depth-1,True,callable);b1=expr(d,env+[d+'.'+k+'.b1'],depth-1,True,callable)
   B.defs[d]['sites'][k]=['case_of',subj,'c',[[0,b0],[1,b1]],None];return k
  if form=='call':return B.s(d,['call','f',[rec() for _ in B.defs['f']['parameters']]])
  raise AssertionError(form)
 inp=val(2);depth=2+rng.randrange(3);env=['main.p']
 if kind in ('jump','non-tail'):
  n=rng.randrange(0,7);inp=chain(n);B.add('f',['q'])
  base=B.lit('f',rng.randrange(0,10));x=B.loc('f','f.r1.x');selfcall=B.s('f',['call','f',[x]])
  result=selfcall if kind=='jump' else B.s('f',['prim',rng.choice(['add','sub','compare']),[selfcall,B.lit('f',rng.randrange(0,9))]])
  # nest structural let in rule body on half jumps; self call remains in whole-result position through let.
  if kind=='jump' and rng.randrange(2):
   # A paid literal initializer not used. Body is selfcall.
   init=B.lit('f',rng.randrange(1,20));result=B.s('f',['let',init,result])
  B.rules('f',[([['con','c',0,[]]],base),([['con','c',1,[['var','x']]]],result)])
  root=B.s('main',['call','f',[B.loc('main','main.p')]])
 elif kind in ('call','ruled'):
  k=1+rng.randrange(2);pars=['p'+str(j) for j in range(k)];B.add('f',pars)
  if kind=='call':B.root('f',expr('f',[f'f.{p}' for p in pars],depth-1,True,False))
  else:
   pat=[['con','c',rng.randrange(2),[['var','x']]]]+[['var','v'+str(j)] for j in range(1,k)]
   b0=expr('f',['f.r0.x']+[f'f.r0.v{j}' for j in range(1,k)],depth-1,True,False)
   rows=[(pat,b0)]
   if rng.randrange(3):
    pats=[['var','v'+str(j)] for j in range(k)];b1=expr('f',[f'f.r1.v{j}' for j in range(k)],depth-1,True,False);rows.append((pats,b1))
   B.rules('f',rows)
  root=expr('main',env,depth,True,True,'call')
 else:
  choice={'arithmetic':'prim','tuple-case':rng.choice(['tuple','case']),'get-length':rng.choice(['get','length']),'analysis':'analysis','let':'let','cuts':rng.choice(['prim','tuple','case','get','length','let','analysis'])}[kind]
  root=expr('main',env,depth,True,False,choice)
 B.root('main',root);d=B.doc(f'p{i:04d}',inp);d['batch']='DOT0362';d['declarations']=[['c',2]]
 if kind=='cuts':
  if i%4==9%4:d['context']['schedule']={'selection':['main','entry',1],'after':rng.choice(['before-quote','hold','commit']),'cause':'draw-stop'}
  else:d['grant']={'W':rng.randrange(0,140),'C':rng.randrange(0,20)}
 return kind,d
def raw(d):return (json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def panel():
 for i in range(2000):
  k,d=make(i);b=raw(d);yield i,k,d,b
if __name__=='__main__':
 for i,k,d,b in panel():print(json.dumps({'i':i,'category':k,'sha256':hashlib.sha256(b).hexdigest(),'document':d},ensure_ascii=False,separators=(',',':')))
