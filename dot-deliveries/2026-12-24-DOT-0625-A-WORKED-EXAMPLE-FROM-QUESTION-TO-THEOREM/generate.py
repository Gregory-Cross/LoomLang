import json,sys,pathlib
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
# Source tree is written in the same ordinary JSON expression vocabulary as program documents.
# None is used in the else of the arity test.  Arity=3 then compare a*a vs n+b*b.
sites={
'root':['case_of','sizeTest','order',[[1,'eqTest']],'invalid'],
'sizeTest':['prim','compare',['size','three']],
'size':['length','sizeInput'], 'sizeInput':['local','main.x'],
'three':['literal','three'], 'invalid':['literal','none'],
'eqTest':['prim','compare',['squareA','sumNB']],
'squareA':['prim','mul',['aL','aR']],
'sumNB':['prim','add',['fieldN','squareB']],
'squareB':['prim','mul',['bL','bR']],
}
for s,i in [('aL',1),('aR',1),('bL',2),('bR',2),('fieldN',0)]:
 sites[s]=['get',s+'Input',s+'Index']
 sites[s+'Input']=['local','main.x'];sites[s+'Index']=['literal',['zero','one','two'][i]]
program={'entry':'main','definitions':{'main':{'parameters':['x'],'root':'root','sites':sites}}}
# No duplicate catalogue content: recursively intern equal raw input values.
def make(name,x,grant=10**8):
 pool={'zero':0,'one':1,'two':2,'three':3,'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
 def add(v):
  if isinstance(v,int): rev=v
  elif isinstance(v,list):rev=['tuple',[add(w) for w in v]]
  else: raise TypeError(v)
  for k,w in pool.items():
   if w==rev:return k
  k='d'+str(len(pool));pool[k]=rev;return k
 root=add(x)
 return {'batch':'math625','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'squares','schedule':'no-external-interruption','scope':'serial-root'}, 'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':grant,'C':grant},'declarations':[],'program':program,'selection':['main','eqTest',1],'builtin_pool':[]}
cases={'yes':[45,7,2],'less':[45,6,2],'greater':[45,8,2],'zero':[0,0,0],'short':[45,7],'long':[45,7,2,0],'wrongfield':[45,[],2],'scalar':45,'large':[999999,500000,499999]}
for n,x in cases.items():
 (out/(n+'.json')).write_text(json.dumps(make(n,x),indent=2)+'\n')
(out/'cut.json').write_text(json.dumps(make('cut',[45,7,2],0),indent=2)+'\n')
# The exact resolved expression: owner/site strings; the branch payload occupies local 0.
q=lambda s:json.dumps(s)
def expr(s,shift=0):
 t=sites[s];k=t[0];z=f'⟨"main",{q(s)}⟩'; e=lambda r,b=shift:expr(r,b)
 if k=='local':return f'(.loc {z} {shift})'
 if k=='literal':return f'(.lit {z} '+({'zero':'(.nat 0)','one':'(.nat 1)','two':'(.nat 2)','three':'(.nat 3)','none':'.none'}[t[1]])+')'
 if k=='prim':return f'(.prim {z} .{t[1]} {e(t[2][0])} {e(t[2][1])})'
 if k=='get':return f'(.get {z} {e(t[1])} {e(t[2])})'
 if k=='length':return f'(.len {z} {e(t[1])})'
 if k=='case_of':return f'(.caseOf {z} {e(t[1])} order [(1,{e(t[3][0][1],1)})] (some {e(t[4])}))'
 raise ValueError(k)
lean=['import Shelf4.Reading','namespace LoomE4.Squares625','set_option maxRecDepth 10000']
for name in ['aL','aR','bL','bR','fieldN','squareA','squareB','sumNB','eqTest']:
 lean.append(f'def {name} : Expr := {expr(name,1)}')
lean += [f'def sizeTest : Expr := {expr("sizeTest")}',f'def invalid : Expr := {expr("invalid")}',
 'def body : Expr := .caseOf ⟨"main","root"⟩ sizeTest order [(1,eqTest)] (some invalid)',
 'def mainDef : Def := ⟨"main",1,.plain body⟩',
 'def program : Program := ⟨[],[mainDef],0⟩',
 'theorem main_value (vs:List Value) : program.value 0 vs=ev program.value vs body := value_plain (d:=mainDef) rfl rfl',
 'end LoomE4.Squares625']
(out/'SquaresProgram.lean').write_text('\n'.join(lean)+'\n')
