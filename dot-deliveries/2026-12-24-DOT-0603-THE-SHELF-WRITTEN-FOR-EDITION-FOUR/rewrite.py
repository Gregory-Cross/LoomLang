"""Four frozen candidates; source before measurements, no original modifications."""
import pathlib,json,sys,hashlib,copy
root=pathlib.Path(sys.argv[1]);dst=pathlib.Path(sys.argv[2]);dst.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(p.read_bytes())
def dump(p,obj):p.write_bytes(json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=False).encode()+b'\n')
def old(n):return load(next((root/'inputs/examples').glob(n+'*/program.json')))
def defn(name,params,sites,root='r'):return dict(parameters=params,root=root,sites=sites)
def renamed(defs,src,to):
 # Only direct 0595 mul/mmul definitions renamed; local owner label must follow.
 d=copy.deepcopy(defs[src]);params=d['parameters']
 for v in d['sites'].values():
  if v[0]=='local':assert v[1].startswith(src+'.');v[1]=to+v[1][len(src):]
 return d
prior=next((root/'inputs/dot-deliveries').glob('*0595*'));helpers=load(prior/'program.json')['program']['definitions']
a=old('03');a['program']['definitions']['sum']=defn('sum',['n'],{
 'r':['prim','shr',['product','shift']], 'product':['prim','mul',['a','plus']],
 'a':['local','sum.n'],'plus':['prim','add',['b','one']], 'b':['local','sum.n'],
 'one':['literal','one'],'shift':['literal','one']})
dump(dst/'03-recursive-sum.json',a)
a=old('08')
for n in ('mul','mmul','pow','powbin'):a['program']['definitions'][n]=copy.deepcopy(helpers[n])
dump(dst/'08-prime-proof-tree.json',a)
a=old('10');a['program']['definitions']['mul']=renamed(helpers,'mul','mul');dump(dst/'10-pell-least-solution.json',a)
a=old('12');a['program']['definitions']['nmul']=renamed(helpers,'mul','nmul')
a['program']['definitions']['f_mmul']=renamed(helpers,'mmul','f_mmul')
a['program']['definitions']['q_rem']=defn('q_rem',['n','d'],{
 'r':['get','pair','one'],'pair':['prim','divmod',['a','b']],
 'a':['local','q_rem.n'],'b':['local','q_rem.d'],'one':['literal','one']})
dump(dst/'12-irreducible-polynomial.json',a)
