"""Generate branch-specific exact Computes witnesses from the bound AST.
No proof by evaluation: each visited expression uses paid semantic Rules.
Every comparison outcome is an explicit branch premise proved using omega.
Recursive/helper calls use exactly the named Computes premises."""
import sys,pathlib,json
prior=pathlib.Path(sys.argv[2]);s=(prior/'resolve.py').read_text()
exec(s[:s.index("print('import")])
def N(a):return ('nat',a)
def T(*a):return ('tuple',list(a))
def C(n,j,p):return ('case',n,j,p)
empty=T()
def show(v):
 if v[0]=='nat':return '(.nat '+str(v[1])+')'
 if v[0]=='tuple':return '(.tuple ['+', '.join(map(show,v[1]))+'])'
 if v[0]=='case':return f'(.case {choice(v[1])} {v[2]} {show(v[3])})'
 if v[0]=='value':return v[1]
 if v[0]=='list':return '(.tuple '+v[1]+')'
 raise ValueError(v)
def dec(k):
 v=x['pool'][k]
 if type(v)==int:return N(v)
 if v[0]=='tuple':return T(*(dec(y) for y in v[1]))
 return C(v[1],v[3],dec(v[4]))
def mkargs(hs):
 if not hs:return 'obtains_nil'
 if len(hs)==1:return f'(obtains_one {hs[0]})'
 if len(hs)==2:return f'(obtains_two {hs[0]} {hs[1]})'
 return f'(obtains_cons {hs[0]} {mkargs(hs[1:])})'
def prove(d,name,params,hyps,choices,calls,out,override=None,getters=None,compact=False):
 getters=getters or {}
 pathmap={}
 def collect(o,path):
  pathmap[o]=path
  a=D[d]['sites'][o];t=a[0]
  kids=([a[1],a[2]] if t in ('let','get') else a[2] if t in ('prim','call') else a[1] if t=='tuple' else [a[1]] if t=='length' else [a[1]]+[z for _,z in a[3]]+([a[4]] if a[4] is not None else []) if t=='case_of' else [])
  for i,k in enumerate(kids):collect(k,path+[i])
 collect(D[d]['root'],[])
 def actual(o,env):
  return f'(sourceAt {d}Body {pathmap[o]})' if compact else expr(d,o,env,[])
 lines=[];con=lines.append
 vals=override or [N(a) for a in params];namesenv=[d+'.'+a for a in params]
 def walk(o,env,vs):
  a=D[d]['sites'][o];tag=a[0];nm='h_'+o
  def e(s):return walk(s,env,vs)
  if tag=='local':v=vs[env.index(a[1])];pr='computes_loc rfl'
  elif tag=='literal':v=dec(a[1]);pr='computes_lit'
  elif tag=='length':
   vv,h=e(a[1]);v=N(f'({vv[1]}.length)' if vv[0]=='list' else len(vv[1]));pr=f'computes_len {h}'
  elif tag=='get':
   vv,h=e(a[1]);ii,k=e(a[2])
   if o in getters:
    v,hs=getters[o];pr=f'computes_get_inside {h} {k} {hs}'
   else:v=vv[1][int(ii[1])];pr=f'computes_get {h} {k}'
  elif tag=='tuple':
   args=[e(s) for s in a[1]];v=T(*(a[0] for a in args));pr=f'computes_tup {mkargs([a[1] for a in args])}'
  elif tag=='prim':
   u,h=e(a[2][0]);v,k=e(a[2][1]);assert u[0]==v[0]=='nat'
   lhs,rhs=u[1],v[1]
   if a[1]=='compare':
    z=choices[o];v=C('order',z,empty)
    ast=actual(o,env)
    con(f'  have {nm} : Computes program [{", ".join(map(show,vs))}] {ast} (orderOf {lhs} {rhs}) _ := computes_compare {h} {k}')
    facts = [f'show {lhs} < {rhs} by omega'] if z==0 else [f'show ¬ {lhs} < {rhs} by omega',f'show {lhs} = {rhs} by omega' if z==1 else f'show {lhs} ≠ {rhs} by omega']
    con(f'  rw [show orderOf {lhs} {rhs} = {show(v)} from by simp [orderOf,order,Value.empty,{", ".join(facts)}]] at {nm}')
    return v,nm
   assert a[1] in ('add','sub')
   v=N(f'({lhs} {"+" if a[1]=="add" else "-"} {rhs})');pr=f'computes_{a[1]} {h} {k}'
  elif tag=='let':
   u,h=e(a[1]);v,k=walk(a[2],[d+'.'+o]+env,[u]+vs);pr=f'computes_let {h} {k}'
  elif tag=='case_of':
   u,h=e(a[1]);assert u[0]=='case';num=u[2];t=dict(a[3])[num]
   v,k=walk(t,[d+'.'+o+'.b'+str(num)]+env,[u[3]]+vs);pr=f'computes_caseOf {h} (by rfl) {k}'
  elif tag=='call':
   args=[e(s) for s in a[2]];v,hp=calls[o];pr=f'computes_call {mkargs([a[1] for a in args])} rfl rfl {hp}'
  else:raise ValueError(a)
  ast=actual(o,env)
  con(f'  have {nm} : Computes program [{", ".join(map(show,vs))}] {ast} {show(v)} _ := {pr}')
  return v,nm
 v,h=walk(D[d]['root'],namesenv,vals)
 con(f'  exact ⟨_, {h}⟩')
 line=f'theorem {name} '+hyps+f' :\n    ∃ cost, Computes program [{", ".join(map(show,vals))}] {d}Body {show(v)} cost := by'
 out.write(line+'\n'+'\n'.join(lines)+f'\n#print axioms {name}\n\n')
def module(fn):
 out=pathlib.Path(sys.argv[3])/fn
 f=out.open('w');f.write('import PrimeProgram\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000\nset_option maxHeartbeats 2000000\n');return f
f=module('MulstepBase.lean')
prove('mulstep','mulstep_base',['x','y','p'],'(x y p : Nat) (h : y<p+p)',{'s6':2},{},f)
f.write('end LoomE3.ShelfPrime\n');f.close()
for outer,cond in [(0,'p+p<y'),(1,'p+p=y')]:
 f=module(f'MulstepBranch{outer}.lean')
 for inner,c2 in [(0,'r<p'),(1,'r=p'),(2,'p<r')]:
  prove('mulstep',f'mulstep_{outer}_{inner}',['x','y','p'],f'(x y p r z : Nat) (pc : Pair) (h : {cond}) (hR : {c2})\n    (hr : Computes program [.nat (x+x),.nat y,.nat (p+p)] mulstepBody (.tuple [.nat r,.nat z]) pc)',{'s6':outer,'s25':inner},{'s13':(T(N('r'),N('z')),'hr')},f)
 f.write('end LoomE3.ShelfPrime\n');f.close()
# Multiplication wrappers, shared source structure; concrete call result is z.
for d in ['mul','mmul']:
 mod=d=='mmul';params=['a','b']+(['n'] if mod else []);head='(a b '+('n ' if mod else '')+': Nat)'
 for group,its in [('Early',[(0,{'s2':1},'(ha:a=0)'),(1,{'s2':2,'s10':1},'(ha:0<a) (hb:b=0)'),(2,{'s2':2,'s10':2,'s18':1},'(ha:a=1) (hb:0<b)'),(3,{'s2':2,'s10':2,'s18':2,'s26':1},'(ha:1<a) (hb:b=1)')]),('Rec',[(4+j,{'s2':2,'s10':2,'s18':2,'s26':2,'s33':j},'(ha:1<a) (hb:1<b) '+f'(ord : a {["<","=",">"][j]} b)') for j in range(3)])]:
  f=module(f'{d.capitalize()}{group}.lean')
  for idx,ch,hyp in its:
   calls={}
   if idx>=4:
    j=idx-4;ss=([37,44,51] if mod else [37,43,49])[j];args=['b','a'] if j==0 else ['a','b']
    if mod:args+=['1','n']
    else:args+=['1']
    hyp+=f' (z : Nat) (pc : Pair) (hr : Computes program [{", ".join(map(show,map(N,args)))}] {("mmstep" if mod else "mulstep")}Body (.tuple [.nat 0,.nat z]) pc)'
    calls[f's{ss}']=(T(N('0'),N('z')),'hr')
   prove(d,f'{d}_branch{idx}',params,head+' '+hyp,ch,calls,f)
  f.write('end LoomE3.ShelfPrime\n');f.close()
# modular chunk multiplication/power: arbitrary already-computed square/doubled residue a2,
# recursive returned tuple r,z; high branch computes addmod or mmul(z,x,n) = w.
for d,helper in [('mmstep','addmod'),('powstep','mmul')]:
 arg='x' if d=='mmstep' else 'g'; vname='y' if d=='mmstep' else 'e';params=[arg,vname,'p','n']
 f=module(d.capitalize()+'Base.lean')
 prove(d,d+'_base',params,f'({arg} {vname} p n : Nat) (h : {vname}<p+p)',{'s6':2},{},f)
 f.write('end LoomE3.ShelfPrime\n');f.close()
 for j,cond in [(0,f'p+p<{vname}'),(1,f'p+p={vname}')]:
  f=module(d.capitalize()+f'Branch{j}.lean')
  for k,cond2 in [(0,'r<p'),(1,'r=p'),(2,'p<r')]:
   hs=f'({arg} {vname} p n a2 r z : Nat) (c1 c2 : Pair) (h : {cond}) (hR : {cond2})\n    (hDouble : Computes program [.nat {arg},.nat {arg},.nat n] {helper}Body (.nat a2) c1)\n    (hr : Computes program [.nat a2,.nat {vname},.nat (p+p),.nat n] {d}Body (.tuple [.nat r,.nat z]) c2)'
   calls={'s14':(N('a2'),'hDouble'),'s13':(T(N('r'),N('z')),'hr')}
   if k:
    hs+=f'\n    (w : Nat) (c3 : Pair) (hAdd : Computes program [.nat z,.nat {arg},.nat n] {helper}Body (.nat w) c3)'
    calls['s37']=(N('w'),'hAdd')
   prove(d,f'{d}_{j}_{k}',params,hs,{'s6':j,'s27':k},calls,f)
  f.write('end LoomE3.ShelfPrime\n');f.close()
f=module('PowBranches.lean')
for i,ch,hyp,calls in [
 (0,{'s2':1},'(he:e=0)',{}),
 (1,{'s2':2,'s10':1},'(he:e=1)',{}),
 (2,{'s2':2,'s10':2,'s18':1},'(he:e=2) (z:Nat) (pc:Pair) (hr:Computes program [.nat g,.nat g,.nat n] mmulBody (.nat z) pc)',{'s31':(N('z'),'hr')}),
 (3,{'s2':2,'s10':2,'s18':2},'(he:2<e) (z:Nat) (pc:Pair) (hr:Computes program [.nat g,.nat e,.nat 1,.nat n] powstepBody (.tuple [.nat 0,.nat z]) pc)',{'s25':(T(N('0'),N('z')),'hr')})]:
 prove('pow',f'pow_branch{i}',['g','e','n'],'(g e n : Nat) '+hyp,ch,calls,f)
f.write('end LoomE3.ShelfPrime\n');f.close()
f=module('ProdBranches.lean')
prove('prod','prod_base',['lim','acc','q','k'],'(lim acc q k : Nat) (hk : k=0)',{'s2':1},{},f)
for j,cond in [(0,'m<lim'),(1,'m=lim'),(2,'lim<m')]:
 hs=f'(lim acc q k m : Nat) (hk:0<k) (hm:{cond}) (c1:Pair) (h1:Computes program [.nat acc,.nat q] mulBody (.nat m) c1)'
 calls={'s9':(N('m'),'h1')}
 if j<2:
  hs+=' (z:Nat) (c2:Pair) (h2:Computes program [.nat lim,.nat m,.nat q,.nat (k-1)] prodBody (.nat z) c2)'
  calls['s20']=(N('z'),'h2')
 prove('prod',f'prod_branch{j}',['lim','acc','q','k'],hs,{'s2':2,'s14':j},calls,f)
f.write('end LoomE3.ShelfPrime\n');f.close()

def V(x):return ('value',x)
def L(x):return ('list',x)
params=['n','lim','g','fs','i','prev','acc','len']
vals=[N('n'),N('lim'),N('g'),L('fs'),N('i'),N('prev'),N('acc'),N('len')]
head='(n lim g : Nat) (fs : List Value) (i prev acc len : Nat)'
for group,js in enumerate([[j] for j in range(8)]):
 f=module(f'RowsStep{group}.lean');f.close()
 p=pathlib.Path(sys.argv[3])/f'RowsStep{group}.lean'
 f=p.open('w');f.write('import SourcePath\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000\nset_option maxHeartbeats 4000000\n')
 for j in js:
  ktag=j//4;ttag=(j//2)%2;ptag=2 if j%2 else 0
  h=f"""{head} (q k t u acc2 : Nat) (child ret : Value) (c1 c2 c3 c4 c5 : Pair)
    (hi:i<len) (hq:0<q) (hk:0<k) (ht:0<t) (hprev:prev<q) (hqn:q<n)
    (hkl:k {"<" if ktag==0 else "="} lim) (htl:t {"<" if ttag==0 else "="} lim)
    (hqt:q*t=lim) (hu:u {"<" if ptag==0 else ">"} 1) (ha2:0<acc2)
    (hrow:fs[i]?=some (.tuple [.nat q,.nat k,.nat t,child]))
    (hm:Computes program [.nat q,.nat t] mulBody (.nat (q*t)) c1)
    (hc:Computes program [.nat q,child] primeBody (.case truth 1 .empty) c2)
    (hp:Computes program [.nat g,.nat t,.nat n] powBody (.nat u) c3)
    (ha:Computes program [.nat lim,.nat acc,.nat q,.nat k] prodBody (.nat acc2) c4)
    (hr:Computes program [.nat n,.nat lim,.nat g,.tuple fs,.nat (i+1),.nat q,.nat acc2,.nat len] rowsBody ret c5)"""
  ch={'s1':0,'s10':1,'s36':2,'s45':2,'s54':2,'s63':2,'s72':0,'s81':2,'s90':ktag,'s99':2,'s108':ttag,'s117':1,'s133':ptag,'s151':2}
  calls={'s118':(N('(q*t)'),'hm'),'s127':(C('truth',1,empty),'hc'),'s134':(N('u'),'hp'),'s144':(N('acc2'),'ha'),'s158':(V('ret'),'hr')}
  prove('rows',f'rows_step{j}',params,h,ch,calls,f,vals,{'s5':(T(N('q'),N('k'),N('t'),V('child')),'hrow')},True)
 f.write('end LoomE3.ShelfPrime\n');f.close()
f=(pathlib.Path(sys.argv[3])/'RowsBase.lean').open('w')
f.write('import SourcePath\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000\n')
for j in range(3):
 prove('rows',f'rows_done{j}',params,head+f' (hi:i=len) (ha : acc {["<","=",">"][j]} lim)',{'s1':1,'s170':j},{},f,vals,compact=True)
prove('rows','rows_past',params,head+' (hi:len<i)',{'s1':2},{},f,vals,compact=True)
f.write('end LoomE3.ShelfPrime\n');f.close()

f=(pathlib.Path(sys.argv[3])/'PrimeBranches.lean').open('w')
f.write('import SourcePath\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000\nset_option maxHeartbeats 4000000\n')
prove('prime','prime_leaf_yes',['n','cert'],'(n : Nat) (hn:n=2)',{'s2':2,'s11':2,'s22':1,'s30':1},{},f,[N('n'),C('pcert',0,empty)],compact=True)
h="""(n g : Nat) (fs : List Value) (hn:2<n) (hg1:1<g) (hg:g<n) (hfs:0<fs.length)
    (c1 c2 : Pair)
    (hr:Computes program [.nat n,.nat (n-1),.nat g,.tuple fs,.nat 0,.nat 1,.nat 1,.nat fs.length] rowsBody (.case truth 1 .empty) c1)
    (hp:Computes program [.nat g,.nat (n-1),.nat n] powBody (.nat 1) c2)"""
ch={'s2':2,'s11':2,'s39':2,'s48':1,'s66':2,'s75':2,'s84':0,'s96':2,'s105':2,'s128':1}
calls={'s117':(C('truth',1,empty),'hr'),'s129':(N('1'),'hp')}
prove('prime','prime_node_yes',['n','cert'],h,ch,calls,f,[N('n'),C('pcert',1,T(N('g'),L('fs')))],compact=True)
f.write('end LoomE3.ShelfPrime\n');f.close()
f=(pathlib.Path(sys.argv[3])/'PrimeReject.lean').open('w')
f.write('import SourcePath\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000\nset_option maxHeartbeats 4000000\n')
prove('prime','prime_leaf_wrong',['n','cert'],'(n : Nat) (hn:2<n)',{'s2':2,'s11':2,'s22':2},{},f,[N('n'),C('pcert',0,empty)],compact=True)
h2=h.replace('(c1 c2 : Pair)','(u : Nat) (hu:u<1) (c1 c2 : Pair)').replace('(.nat 1) c2','(.nat u) c2')
ch={'s2':2,'s11':2,'s39':2,'s48':1,'s66':2,'s75':2,'s84':0,'s96':2,'s105':2,'s128':0}
calls={'s117':(C('truth',1,empty),'hr'),'s129':(N('u'),'hp')}
prove('prime','prime_node_final_wrong',['n','cert'],h2,ch,calls,f,[N('n'),C('pcert',1,T(N('g'),L('fs')))],compact=True)
f.write('end LoomE3.ShelfPrime\n');f.close()
f=(pathlib.Path(sys.argv[3])/'RowsReject.lean').open('w')
f.write('import SourcePath\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000\nset_option maxHeartbeats 4000000\n')
params=['n','lim','g','fs','i','prev','acc','len'];vals=[N('n'),N('lim'),N('g'),L('fs'),N('i'),N('prev'),N('acc'),N('len')]
h="""(n lim g : Nat) (fs : List Value) (i prev acc len q k t : Nat) (child : Value) (c1 c2 : Pair)
    (hi:i<len) (hq:0<q) (hk:0<k) (ht:0<t) (hprev:prev<q) (hqn:q<n)
    (hkl:k<lim) (htl:t<lim) (hqt:q*t=lim)
    (hrow:fs[i]?=some (.tuple [.nat q,.nat k,.nat t,child]))
    (hm:Computes program [.nat q,.nat t] mulBody (.nat (q*t)) c1)"""
ch={'s1':0,'s10':1,'s36':2,'s45':2,'s54':2,'s63':2,'s72':0,'s81':2,'s90':0,'s99':2,'s108':0,'s117':1}
calls={'s118':(N('(q*t)'),'hm'),'s127':(C('truth',0,empty),'hc')}
prove('rows','rows_bad_child',params,h+' (hc:Computes program [.nat q,child] primeBody (.case truth 0 .empty) c2)',ch,calls,f,vals,{'s5':(T(N('q'),N('k'),N('t'),V('child')),'hrow')},True)
ch['s133']=1;calls['s127']=(C('truth',1,empty),'hc');calls['s134']=(N('1'),'hp')
prove('rows','rows_bad_power',params,h+' (hc:Computes program [.nat q,child] primeBody (.case truth 1 .empty) c2) (c3:Pair) (hp:Computes program [.nat g,.nat t,.nat n] powBody (.nat 1) c3)',ch,calls,f,vals,{'s5':(T(N('q'),N('k'),N('t'),V('child')),'hrow')},True)
f.write('end LoomE3.ShelfPrime\n');f.close()
