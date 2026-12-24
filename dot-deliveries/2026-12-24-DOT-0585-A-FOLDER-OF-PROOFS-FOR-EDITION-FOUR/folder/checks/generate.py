"""Generate one Lean file for a resolved E4 program; no theorem of its totality.
Usage python generate.py program.json output.lean.  Run with project LEAN_PATH.
Comparison is separate read_json.py vs the Lean Dump program printed by --run.
"""
import json,sys,pathlib,re
def once(ps):
 d={}
 for k,v in ps:
  if k in d:raise ValueError('duplicate member')
  d[k]=v
 return d
def nat(x):return type(x)==int and x>=0
def need(b,msg):
 if not b:raise ValueError(msg)
def s(x):
 need(type(x)==str and all(not 0xd800<=ord(c)<=0xdfff for c in x),'Unicode scalar required')
 if all(32<=ord(c)<127 for c in x):return json.dumps(x,ensure_ascii=True)
 return '(String.ofList ['+', '.join('Char.ofNat '+str(ord(c)) for c in x)+'])'
def nameok(x):return type(x)==str and bool(x) and '.' not in x
OPS={'add':'add','sub':'sub','compare':'compare','and':'band','or':'bor','xor':'bxor','shl':'shl','shr':'shr','mul':'mul','divmod':'divmod'}
def arr(xs):return '['+', '.join(xs)+']'
def ch(n,k):return '⟨'+s(n)+', '+str(k)+'⟩'
def ident(n):return '«'+n+'»' if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_-]*',n) and not n.startswith('ENC_') else '«ENC_'+n.encode('utf8').hex()+'»'
def name(n):return 'body_'+n
class Generate:
 def __init__(self,d):
  need(set(d)=={'program','pool','declarations','builtin_pool'},'document keys')
  self.p=d['program'];need(set(self.p)=={'entry','definitions'},'program keys')
  self.defs=self.p['definitions'];self.names=list(self.defs);self.pool=d['pool'];self.decl=list(d['declarations'].items()) if isinstance(d['declarations'],dict) else d['declarations'];self.c={'option':2,'order':3,'truth':2}
  for n,k in self.decl:need(n not in self.c and nat(k) and k>0,'choice');self.c[n]=k
  need(self.p['entry'] in self.defs and len(self.defs[self.p['entry']]['parameters'])==1,'entry')
  need(len({ident(name(n)) for n in self.names})==len(self.names),'name encoding collision')
  for n in self.names:need(nameok(n),'definition name')
  for r in d['builtin_pool']:self.value(r,())
  vals=[self.value(r,()) for r in self.pool]
  need(len(set(vals))==len(vals),'duplicate pool content')
 def choice(self,n,j=None):
  k=self.c[n];need(j is None or nat(j) and j<k,'range');return ch(n,k)
 def value(self,r,path):
  need(r not in path,'pool cycle')
  v=self.pool[r];path=path+(r,)
  if nat(v):return f'(.nat {v})'
  need(type(v)==list,'pool form')
  if v[0]=='natural':
   need(len(v)==3 and nat(v[1]) and isinstance(v[2],str) and len(v[2])==v[1] and v[1]>0 and all(c in '01' for c in v[2]) and (v[1]==1 or v[2][-1]=='1'),'binary natural')
   return f'(.nat {int(v[2][::-1],2)})'
  if v[0]=='tuple':need(len(v)==2,'tuple');return '(.tuple '+arr(self.value(x,path) for x in v[1])+')'
  need(v[0]=='case' and len(v)==5 and self.c[v[1]]==v[2],'case literal')
  return '(.case '+self.choice(v[1],v[3])+' '+str(v[3])+' '+self.value(v[4],path)+')'
 def pat(self,p):
  if p[0]=='var':
   need(len(p)==2 and nameok(p[1]),'pattern');return '.var',[p[1]]
  need(p[0]=='con' and len(p)==4 and len(p[3])<=1,'pattern')
  h=self.choice(p[1],p[2])+' '+str(p[2])
  if not p[3]:return '(.con0 '+h+')',[]
  x,vs=self.pat(p[3][0]);return '(.con1 '+h+' '+x+')',vs
 def expr(self,n,t,env):
  need(t not in self.seen,'cycle/shared site not permitted');self.seen.add(t)
  x=self.defs[n]['sites'][t];k=x[0];at='⟨'+s(n)+', '+s(t)+'⟩'
  def f(z,e=env):return self.expr(n,z,e)
  if k=='local':need(len(x)==2 and env.count(x[1])==1,'local');body='loc '+at+' '+str(env.index(x[1]))
  elif k=='literal':need(len(x)==2,'lit');body='lit '+at+' '+self.value(x[1],())
  elif k=='let':need(len(x)==3,'let');body='letIn '+at+' '+f(x[1])+' '+f(x[2],[n+'.'+t]+env)
  elif k=='call':
   need(len(x)==3 and len(x[2])>0 and len(x[2])==len(self.defs[x[1]]['parameters']),'call arity');body='call '+at+' '+str(self.names.index(x[1]))+' '+arr(f(z) for z in x[2])
  elif k=='tuple':need(len(x)==2,'tuple');body='tup '+at+' '+arr(f(z) for z in x[1])
  elif k=='case':need(len(x)==4,'case');body='cas '+at+' '+self.choice(x[1],x[2])+' '+str(x[2])+' '+f(x[3])
  elif k=='case_of':
   need(len(x)==5,'analysis');c=self.choice(x[2]);js=[a[0] for a in x[3]]
   need(len(set(js))==len(js) and all(nat(j) and j<self.c[x[2]] for j in js) and (x[4] is not None or len(js)==self.c[x[2]]),'analysis coverage')
   subject=f(x[1]);branches=arr('('+str(j)+', '+f(b,[n+'.'+t+'.b'+str(i)]+env)+')' for i,(j,b) in enumerate(x[3]));els='none' if x[4] is None else '(some '+f(x[4])+')';body='caseOf '+at+' '+subject+' '+c+' '+branches+' '+els
  elif k=='prim':
   need(len(x)==3 and x[1] in OPS and len(x[2])==2,'prim');a,b=x[2];l=f(a);r=l if a==b else f(b);body='prim '+at+' .'+OPS[x[1]]+' '+l+' '+r
  elif k=='length':need(len(x)==2,'length');body='len '+at+' '+f(x[1])
  elif k=='get':need(len(x)==3,'get');body='get '+at+' '+f(x[1])+' '+f(x[2])
  else:raise ValueError('unsupported operation '+k)
  return '(.'+body+')'
 def build(self):
  out=['import Shelf4.Meaning','open LoomE4','set_option maxRecDepth 100000','set_option maxHeartbeats 20000000','namespace Generated']
  rows=[]
  for n,d in self.defs.items():
   self.seen=set();ps=d['parameters'];need(len(ps)>0 and len(set(ps))==len(ps) and all(nameok(p) and p!='entry' for p in ps) and set(ps).isdisjoint(d['sites']) and all(nameok(t) and t!='entry' for t in d['sites']),'parameters/sites')
   if 'root' in d:
    need(set(d)=={'parameters','root','sites'},'plain keys');b=self.expr(n,d['root'],[n+'.'+p for p in ps]);ty='Expr';wrap='.plain'
   else:
    need(set(d)=={'parameters','rules','sites'} and d['rules'],'rules keys');rs=[]
    for i,r in enumerate(d['rules']):
     need(set(r)=={'patterns','body'} and len(r['patterns'])==len(ps),'rule arity')
     pats=[];vs=[]
     for p in r['patterns']:a,b=self.pat(p);pats.append(a);vs+=b
     need(len(vs)==len(set(vs)),'rule repeated binder')
     body=self.expr(n,r['body'],[n+'.r'+str(i)+'.'+v for v in vs]);rs.append('⟨'+arr(pats)+', '+body+'⟩')
    b=arr(rs);ty='List Rule';wrap='.ruled'
   need(self.seen==set(d['sites']),'unreachable site')
   bn=ident(name(n));dn=ident('definition_'+n);out += [f'-- {n.encode("utf8").hex()} (UTF-8 hex)',f'def {bn} : {ty} :=\n  {b}',f'def {dn} : Def := ⟨{s(n)}, {len(ps)}, {wrap} {bn}⟩'];rows.append((n,bn,dn,ty))
  out.append('def program : Program := ⟨'+arr(ch(n,k) for n,k in self.decl)+', '+arr(dn for _,_,dn,_ in rows)+', '+str(self.names.index(self.p['entry']))+'⟩')
  for i,(n,bn,dn,ty) in enumerate(rows):
   en=ident(n+'_value')
   rhs=f'ev program.value vs {bn}' if ty=='Expr' else f'(firstMatch {bn} vs).bind fun r => ev program.value r.1 r.2'
   lemma='value_plain' if ty=='Expr' else 'value_ruled'
   out += [f'theorem {en} (vs : List Value) : program.value {i} vs = ({rhs}) :=\n  {lemma} (d := {dn}) rfl rfl',f'#print axioms {en}']
  out += ['end Generated',pathlib.Path(__file__).with_name('Printer.inc').read_text(),'def main : IO Unit := IO.print (Dump.program Generated.program)']
  return '\n\n'.join(out)+'\n'
if __name__=='__main__':
 d=json.loads(pathlib.Path(sys.argv[1]).read_text(),object_pairs_hook=once);pathlib.Path(sys.argv[2]).write_text(Generate(d).build())
