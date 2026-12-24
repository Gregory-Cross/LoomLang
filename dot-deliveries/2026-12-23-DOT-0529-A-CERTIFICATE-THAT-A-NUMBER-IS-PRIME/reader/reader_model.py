"""Independent finite probe over resolved JSON AST, not a Loom evaluator run."""
import json, math
from pathlib import Path
P=Path(__file__).parent/'delivery/examples/11-prime-certificate/program.json'
doc=json.loads(P.read_text()); defs=doc['program']['definitions']
class Case(tuple):
    def __new__(cls,name,tag): return tuple.__new__(cls,(name,tag))
NONE=Case('option',0); TRUE=Case('truth',1); FALSE=Case('truth',0)
pool={**{str(n):n for n in range(4)},'true':TRUE,'false':FALSE,'yes':Case('prime',0),'no':Case('not-shown',0)}
def nat(v): return type(v) is int and v>=0
def tup(v): return type(v) is tuple
def prim(op,x,y):
    if not(nat(x) and nat(y)): return NONE
    if op=='compare': return Case('order',(x>y)-(x<y)+1)
    if op=='mul': return x*y
    if op=='add': return x+y
    if op=='sub': return max(0,x-y)
    if op=='divmod': return divmod(x,y) if y else (0,x)
    if op=='and': return x&y
    if op=='shr': return x>>y
    raise Exception(op)
def call(d,args):
    de=defs[d]; env=dict(zip((d+'.'+v for v in de['parameters']),args))
    if d=='answer': # independent interpretation of its two ordered rules
        rules=de['rules']
        for r in rules:
            pat=r['patterns'][0]
            if pat[0]=='var' or type(args[0]) is Case and args[0]==Case(pat[1],pat[2]):
                return evalsite(d,r['body'],env)
    return evalsite(d,de['root'],env)
def evalsite(d,s,env):
    n=defs[d]['sites'][s]; op=n[0]; ev=lambda t:evalsite(d,t,env)
    if op=='local':return env[n[1]]
    if op=='literal':return pool[n[1]]
    if op=='prim':return prim(n[1],*(ev(a) for a in n[2]))
    if op=='call':return call(n[1],[ev(a) for a in n[2]])
    if op=='let':return evalsite(d,n[2],dict(env,**{d+'.'+s:ev(n[1])}))
    if op=='length':
        v=ev(n[1]); return len(v) if tup(v) else NONE
    if op=='get':
        v,i=ev(n[1]),ev(n[2]);return v[i] if tup(v) and nat(i) and i<len(v) else NONE
    if op=='case_of':
        v=ev(n[1])
        if type(v) is Case and v[0]==n[2]:
            for alt,child in n[3]:
                if v[1]==alt:return ev(child)
        return NONE if n[4] is None else ev(n[4])
    raise Exception(op)
def isprime(n):return nat(n) and n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))
leaf=(2,1,()); three=(3,2,((0,1),)); five=(5,2,((0,2),)); seven=(7,3,((0,1),(1,1))); seventeen=(17,3,((0,4),))
cases=[
('valid2',(2,(leaf,)),True),
('valid3',(3,(leaf,three)),True),
('valid5',(5,(leaf,five)),True),
('valid7',(7,(leaf,three,seven)),True),
('valid17',(17,(leaf,seventeen)),True),
('composite15 full Fermat passes',(15,(leaf,three,seven,(15,4,((0,1),(2,1))))),False),
('composite15 incomplete factor only 2',(15,(leaf,(15,4,((0,1),)))),False),
('pseudoprime341 full factors',(341,(leaf,five,seventeen,(341,2,((0,2),(1,1),(2,1))))),False),
('missing exponent',(5,(leaf,(5,2,((0,1),)))),False),
('zero exponent',(5,(leaf,(5,2,((0,0),)))),False),
('duplicate factors',(5,(leaf,(5,2,((0,1),(0,1))))),False),
('future index',(3,(leaf,(3,2,((1,1),)))),False),
('bad unused prefix',(3,((4,1,()),leaf,(3,2,((1,1),)))),False),
('wrong requested',(4,(leaf,)),False),
('wrong row type',(3,(leaf,(3,2,(TRUE,)))),False),
('wrong multiplicity type',(3,(leaf,(3,2,((0,TRUE),)))),False),
('wrong g',(2,((2,TRUE,()),)),False),
('wrong n',(TRUE,((TRUE,1,()),)),False),
('wrong fs',(2,((2,1,TRUE),)),False),
('wrong nodes',(2,TRUE),False),
('wrong root',TRUE,False)]
for name,x,expected in cases:
    got=call('check',[x]); ok=got==Case('prime',0)
    assert ok==expected,(name,got)
# All bounded one-node/empty or one-factor rows, including malformed factor references.
total=len(cases); positive=sum(ex for _,_,ex in cases)
for n in range(14):
  for g in range(14):
    for rows in [(),((0,1),),((1,1),),((0,0),)]:
      ok=call('check',[(n,((n,g,rows),))])==Case('prime',0)
      if ok: assert isprime(n);positive+=1
      total+=1
# Prefix with valid node 2, second node certificate varies.
for n in range(15):
  for g in range(10):
    for k in range(1,5):
      ok=call('check',[(n,(leaf,(n,g,((0,k),))))])==Case('prime',0)
      if ok: assert isprime(n);positive+=1
      total+=1
print(f'{total} independent model probes; {positive} affirmative of which all prime; {len(cases)} targeted controls matched')
