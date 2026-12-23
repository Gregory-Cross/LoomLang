"""Single-site AST mutants, plus output-only member omission mutants."""
import ast,pathlib,json,hashlib,collections
P=pathlib.Path(__file__).resolve().parent
SRC=(P/'base_model.py').read_text()
CMP={ast.Lt:ast.LtE,ast.LtE:ast.Lt,ast.Gt:ast.GtE,ast.GtE:ast.Gt,ast.Eq:ast.NotEq,ast.NotEq:ast.Eq,ast.In:ast.NotIn,ast.NotIn:ast.In,ast.Is:ast.IsNot,ast.IsNot:ast.Is}
BIN={ast.Add:ast.Sub,ast.Sub:ast.Add,ast.Mult:ast.Add,ast.BitAnd:ast.BitOr,ast.RShift:ast.LShift}
# Exclude runtime main CLI branch at final two lines and very large resource cap constants from direct arithmetic mutation.
def sites(tree):
 out=[]
 for n in ast.walk(tree):
  if not hasattr(n,'lineno') or n.lineno>=428:continue
  def add(k,i=0):out.append((n,k,i))
  if isinstance(n,ast.Compare):
   for i,op in enumerate(n.ops):
    if type(op)in CMP:add('cmp',i)
  if isinstance(n,ast.BoolOp):
   for i in range(len(n.values)):add('bool-drop',i)
  if isinstance(n,ast.BinOp) and type(n.op) in BIN:add('bin')
  if isinstance(n,ast.IfExp):add('then');add('else')
  # Deterministic integer boundary changes, from semantic functions only.
  if isinstance(n,ast.Constant) and type(n.value)is int and n.value in (0,1,2,3,4,64,200000) and n.lineno>15:add('bound')
  # Reverse a list at ordered traversal loops only; no unbounded recursion added.
  if isinstance(n,ast.For) and n.lineno in (109,119,125,130,139,157,194,282,294,305,324,365):add('reverse')
  # Explicit bounded arithmetic/value width and three independent counters.
  if isinstance(n,ast.FunctionDef) and n.name in ('bits','number'):
   for w in (16,32,53,64):add('word-width',w)
  if isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Attribute) and n.target.attr in ('n','act','form'):
   for w in (8,16):add('counter-width',w)
 # Coverage of output schema independent of internals: variants remove one particular emitted dictionary key at all depths.
 return out
def enum():
 a=[]
 for n,k,i in sites(ast.parse(SRC)):
  a.append(dict(id='A%03d'%len(a),family=k,line=n.lineno,col=n.col_offset,slot=i,source=ast.unparse(n)[:180]))
 # Every literal keyword of dict construction is a schema candidate, with no runtime mutation except at final emit.
 keys=sorted({kw.arg for n in ast.walk(ast.parse(SRC)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='dict' for kw in n.keywords if kw.arg})
 for key in keys:a.append(dict(id='R%03d'%len(a),family='record-omit',key=key))
 return a
def mutation(idx):
 tree=ast.parse(SRC);n,k,i=sites(tree)[idx]
 if k=='cmp':n.ops[i]=CMP[type(n.ops[i])]()
 elif k=='bool-drop':
  del n.values[i]
  if len(n.values)==1:n.values.append(copy.deepcopy(n.values[0]))
 elif k=='bin':n.op=BIN[type(n.op)]()
 elif k=='bound':n.value+=1
 elif k in ('then','else'):n.test=ast.Constant(k=='then')
 elif k=='reverse':n.iter=ast.Call(func=ast.Name(id='reversed',ctx=ast.Load()),args=[ast.Call(func=ast.Name(id='list',ctx=ast.Load()),args=[n.iter],keywords=[])],keywords=[])
 elif k=='word-width':
  arg='x' if n.name=='bits' else 'n'
  node=ast.parse(f'{arg} = {arg} & {(1<<i)-1}').body[0];n.body.insert(0,node)
 elif k=='counter-width':
  # append modular reduction after increment, including inline suite
  node=ast.parse(f'self.{n.target.attr} &= {(1<<i)-1}').body[0]
  found=False
  for p in ast.walk(tree):
   for name in p._fields:
    v=getattr(p,name,None)
    if isinstance(v,list):
     for j,m in enumerate(v):
      if m is n:v.insert(j+1,node);found=True;break
     if found:break
   if found:break
  assert found
 ast.fix_missing_locations(tree)
 return compile(tree,'model-mutant','exec')
if __name__=='__main__':
 import copy
 a=enum();(P/'MUTANTS.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(collections.Counter(x['family'] for x in a),len(a))
else:import copy
