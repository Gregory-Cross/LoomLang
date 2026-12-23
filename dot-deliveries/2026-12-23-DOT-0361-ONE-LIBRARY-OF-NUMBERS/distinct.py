import json,sys,pathlib,random
from fractions import Fraction
from api import lib,model,NAMES
from oracle import oracle,z,frac,div,integer,bezout,value
q=pathlib.Path(sys.argv[1]);r=list(map(json.loads,(q/'new.jsonl').read_text().splitlines()));seen={(x['op'],json.dumps(x['args'],sort_keys=True)) for x in r}
rng=random.Random(36120261224);ops=[x for x in NAMES['public'] if x not in ('frac_harmeach','frac_harmfinal')];i=0
while len(seen)<5000:
 op=ops[i%len(ops)];i+=1
 a,b=rng.randint(-512,512),rng.randint(-512,512)
 rat=lambda:frac(Fraction(rng.randint(-32,32),rng.randint(1,16)))
 if not op.startswith('frac_'):
  if op=='fromnat':xs=[abs(a)]
  elif op in ('neg','size'):xs=[z(a)]
  elif op=='check':qq,rr=div(a,b);xs=list(map(z,(a,b,qq,rr)))
  else:xs=[z(a),z(b)]
 else:
  k=op[5:]
  if k=='fromint':xs=[z(a)]
  elif k=='read':xs=[(z(a),rng.randint(0,64))]
  elif k=='gcdpublic':xs=[abs(a),abs(b)]
  elif k in ('neg','inv'):xs=[rat()]
  elif k=='solve':xs=[rat() for _ in range(6)]
  elif k in ('checkadd','checkmul'):
   x,y=rat(),rat();c=frac(value(x)+value(y) if k=='checkadd' else value(x)*value(y));u,v=bezout(integer(c[0]),c[1]);xs=[x,y,c,z(u),z(v)]
  else:xs=[rat(),rat()]
 if i%13==0:xs[-1]=(z(a),0)
 if i%17==0 and op in ('check','frac_checkadd','frac_checkmul'):xs[-1]=z(a+1)
 k=(op,json.dumps(lib.pack(tuple(xs)),sort_keys=True))
 if k in seen:continue
 seen.add(k);expect=oracle(op,xs)
 try:
  got,m=model(op,xs);row=dict(key=f'D{i:05}',op=op,args=lib.pack(tuple(xs)),expected=lib.pack(expect),shown=lib.display(got),exact=got==expect,W=m.W,C=m.C,E=m.E)
 except RuntimeError as e:row=dict(key=f'D{i:05}',op=op,args=lib.pack(tuple(xs)),expected=lib.pack(expect),cap=str(e))
 print(json.dumps(row,ensure_ascii=False),flush=True)
