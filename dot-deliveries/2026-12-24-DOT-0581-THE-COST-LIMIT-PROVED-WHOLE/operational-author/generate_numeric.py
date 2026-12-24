# Proof term generator for the explicitly selected actual AST routes; not a prover or oracle.
import pathlib,json,importlib.util
pg=next(pathlib.Path("q0581/inputs/dot-deliveries").glob("*0572*/e4/generate.py"));spec=importlib.util.spec_from_file_location("gen",pg);gmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(gmod)
p=next(pathlib.Path('q0581/inputs/dot-deliveries').glob('*0577*/measurement/P08-reconstructed.json'))
D=json.loads(p.read_text());fs=D['program']['definitions'];pool=D['pool']
params={'powbin':['g','e','n','acc'],'pow':['g','e','n'],'prod':['lim','acc','q','k']}
# semantic symbolic value syntax and exact bounded derivation term
def nat(x):return f'(.nat ({x}))'
def lit(x):
 if type(x)==int:return nat(str(x)),str(x)
 if x[0]=='natural':return nat(str(int(x[2][::-1],2))),str(int(x[2][::-1],2))
 if x[0]=='case':return f'(.case ⟨"{x[1]}",{x[2]}⟩ {x[3]} .empty)',None
 if x[0]=='tuple' and not x[1]:return 'Value.empty',None
 raise ValueError(x)
def gen(name,selectors,hyps):
 f=fs[name];s=f['sites']; env={name+'.'+p:(nat(x),x) for p,x in zip(f['parameters'],params[name])}
 def walk(k,env):
  x=s[k];kind=x[0]
  if kind=='local':
   v,n=env[x[1]];return v,n,f'(Bounded.loc (v:={v}) rfl)'
  if kind=='literal':
   v,n=lit(pool[x[1]]);return v,n,f'(Bounded.lit (v:={v}))'
  if kind=='prim':
   (u,a,pa),(v,b,pb)=map(lambda x:walk(x,env),x[2])
   sym={'compare':None,'sub':'-','shr':'>>>','and':'&&&','mul':'*'}[x[1]]
   expr='orderOf '+f'({a}) ({b})' if sym is None else f'({a}) {sym} ({b})'
   val=f'({expr})' if sym is None else nat(expr)
   return val,None if sym is None else expr,f'(Bounded.prim (v:={u}) (w:={v}) {pa} {pb})'
  if kind=='let':
   v,n,pa=walk(x[1],env);w,m,pb=walk(x[2],{name+'.'+k:(v,n),**env})
   return w,m,f'(Bounded.letIn (v:={v}) {pa} {pb})'
  if kind=='case_of':
   v,n,pa=walk(x[1],env);i=selectors[k];j,br=x[3][i]
   benv={name+'.'+k+'.b'+str(i):('Value.empty',None),**env}
   w,m,pb=walk(br,benv)
   g=gmod.Generate(D);g.seen=set();expr=g.expr(name,br,list(benv))
   ev='['+','.join(v for v,n in benv.values())+']'
   # Selection equality uses actual compare, exact branch value/body.
   pr=f'(by simp [analyse, findArm, orderOf, Value.empty, order, truth, {hyps}] <;> rfl)'
   return w,m,f"(Bounded.caseOf (v:={v}) (env':={ev}) (e':={expr}) {pa} {pr} {pb})"
  if kind=='call':
   vs=[walk(t,env) for t in x[2]]; vals=[v for v,n,p in vs]; nums=[n for v,n,p in vs]
   ls='BoundedList.nil'
   for v,n,p in reversed(vs):ls=f'(BoundedList.cons (v:={v}) {p} {ls})'
   cal=x[1];args=' '.join(f'({n})' for n in nums)
   if cal=='mul': n=' * '.join(f'({a})' for a in nums);lemma=f'(mul_bound D {args} (by omega) (by omega))'
   elif cal=='mmul':n=f'({nums[0]})*({nums[1]})%({nums[2]})';lemma=f'(mmul_bound D {args} hD (by omega) (by omega) (by omega))'
   elif cal=='powbin':n=f'({nums[3]})*({nums[0]})^({nums[1]})%({nums[2]})';lemma='hRec'
   elif cal=='prod':n=f'LoomE4.ShelfPrime.capped ({nums[0]}) ({nums[1]}) ({nums[2]}) ({nums[3]})';lemma='hRec'
   else:raise ValueError(cal)
   return nat(n),n,f'(Bounded.call (vs:=[{",".join(vals)}]) (d:=Generated.definition_{cal}) (e:=Generated.body_{cal}) {ls} rfl rfl {lemma})'
  raise ValueError(x)
 return walk(f['root'],env)
paths={
 'pow0':('powbin',{'n0':1},'h0'),
 'pow1':('powbin',{'n0':2,'n6':1},'h0,h1'),
 'powEven':('powbin',{'n0':2,'n6':2,'n55':1},'h0,h1,hlt,hpar'),
 'powOdd':('powbin',{'n0':2,'n6':2,'n55':2},'h0,h1,hlt,hpar'),
 'pow':('pow',{},'h0'),
 'prod0':('prod',{'s1':1,'s0':1},'h0'),
 'prodLt':('prod',{'s1':2,'s0':0,'s13':0,'s12':0},'h0,hcap,heq'),
 'prodEq':('prod',{'s1':2,'s0':0,'s13':1,'s12':0},'h0,hcap,heq'),
 'prodGt':('prod',{'s1':2,'s0':0,'s13':2,'s12':1},'h0,hcap,heq'),
}
for key,(name,sel,hs) in paths.items():
 try:
  v,n,t=gen(name,sel,hs);print(key,v);pathlib.Path(f'q0581/operational-author/{key}.term').write_text(t+'\n')
 except KeyError as e:print(key,e)
