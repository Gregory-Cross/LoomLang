'''Bound author's exact classifier functions run on independent abstract syntax lowering, no emitter import or native image.'''
import ast, pathlib,sys,json,types,hashlib,collections
from dataclasses import dataclass
Q=pathlib.Path(__file__).resolve().parents[1]; stage=Q/'stage/compiler/m2/machine';p=Q/'inputs/cloud-deliveries/2026-12-23-last-place-final/tools'
sys.path.insert(0,str(p));import draw # only make, never its expected traits/last_places

def extract(path,names,globals):
 source=path.read_text();tree=ast.parse(source);defs=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names];assert {x.name for x in defs}==set(names)
 exec(compile(ast.Module(body=defs,type_ignores=[]),path.name,'exec'),globals);return {x.name:hashlib.sha256(ast.get_source_segment(source,x).encode()).hexdigest() for x in defs}
a={'RULES':'rules','CARRIERS':{'let','analysis','rules'},'dataclass':dataclass};ha=extract(stage/'arms.py',['first','paths','carried','tail_calls','last_calls','Group','groups'],a)
c={'arms':types.SimpleNamespace(**a)};hc=extract(stage/'calls.py',['last_place','self_tail','handed_over','entry_called'],c)

def kids(x):
 t=x[0]
 if t=='let':return x[1:3]
 if t=='case_of':return [x[1],*[b for _,b in x[3]],*([x[4]] if x[4] is not None else [])]
 if t=='tuple':return x[1]
 if t in ('call','prim'):return x[2]
 if t=='case':return [x[3]]
 if t=='get':return x[1:3]
 if t=='length':return x[1:2]
 return []

def oracle(doc):
 prog=doc['program'];defs=prog['definitions'];E=prog['entry'];tail=set();allcalls=set()
 def visit(f,s,whole):
  item=defs[f]['sites'][s];t=item[0]
  if t=='call':allcalls.add((f,s,item[1]));
  if t=='call' and whole:tail.add((f,s,item[1]))
  for k,z in enumerate(kids(item)):visit(f,z,whole and t in ('let','case_of') and k>0)
 for f,d in defs.items():
  for root in ([d['root']] if 'root' in d else [r['body'] for r in d['rules']]):visit(f,root,True)
 called=any(g==E and not (f==E and (f,s,g) in tail) for f,s,g in allcalls)
 eligible={(f,s,g) for f,s,g in tail if f!=g};chosen={(f,s,g) for f,s,g in eligible if f!=E or called}
 return tail,allcalls,eligible,chosen,called

def lowering(doc):
 prog=doc['program'];defs=prog['definitions'];E=prog['entry'];names=[E]+[f for f in defs if f!=E];number={name:k for k,name in enumerate(names)};nodes=[types.SimpleNamespace(op='sentinel',callee=None,args=(),parent=0)];ds=[];ident={}
 for f in names:
  seen={};written=defs[f]
  def node(s,parent,position):
   item=written['sites'][s];t=item[0];i=len(nodes)
   if s in seen:
    prior=nodes[seen[s]]
    assert prior.parent==parent and nodes[parent].op=='prim','shared outside same primitive operand'
    return seen[s]
   seen.setdefault(s,i);ident[i]=(f,s,item[1] if t=='call' else None);n=types.SimpleNamespace(op='analysis' if t=='case_of' else t,parent=parent,position=position,callee=number[item[1]] if t=='call' else None,definition=number[f],args=());nodes.append(n)
   n.args=tuple(node(z,i,j+1) for j,z in enumerate(kids(item)));return i
  if 'root' in written:root=node(written['root'],0,0)
  else:
   root=len(nodes);n=types.SimpleNamespace(op='rules',parent=0,position=0,callee=None,definition=number[f],args=());nodes.append(n);n.args=tuple(node(r['body'],root,j+1) for j,r in enumerate(written['rules']))
  ds.append(types.SimpleNamespace(root=root,sites=tuple(seen.values())))
 return names,nodes,ds,ident
stats=collections.Counter();diff=[];dig=hashlib.sha256()
for seed in range(542,1542):
 d=draw.make(seed);dig.update(json.dumps(d,sort_keys=True,separators=(',',':')).encode()+b'\n');tail,allcalls,eligible,chosen,called=oracle(d);names,nodes,ds,ident=lowering(d);stats['programs']+=1;stats['calls']+=len(allcalls);stats['eligible']+=len(eligible);stats['entry_callable']+=called
 up={ident[i] for i,x in enumerate(nodes) if x.op=='call' and c['last_place'](nodes,i)};actual_called=c['entry_called'](ds,nodes)
 actual={ident[i] for f,definition in enumerate(ds) if f or actual_called for i in c['handed_over'](f,definition,nodes,False,True)}
 stats['chosen']+=len(actual);stats['initial_frame_hands']+=len(c['handed_over'](0,ds[0],nodes,True,True))
 if up!=tail or actual!=chosen or actual_called!=called:diff.append({'seed':seed,'up_add':sorted(up-tail),'up_missing':sorted(tail-up),'add':sorted(actual-chosen),'missing':sorted(chosen-actual),'entry_called':actual_called})
 # Actual group function, room is max all incoming sites including those whose arity may exceed source definition width.
 gs,handing=a['groups'](ds,nodes,actual_called)
 for g in set(gs.values()):
  stats['groups']+=1;assert all(len(nodes[i].args)<=g.room for i,_ in g.ways)
 stats['reference_e3_hands']+=sum(len(c['handed_over'](f,defn,nodes,False,False)) for f,defn in enumerate(ds))
print(json.dumps({'stats':stats,'differences':diff,'draw_digest':dig.hexdigest(),'function_hashes':ha|hc,'scope':'exact isolated function bodies, independently lowered abstract graph, NOT RUN full emitter'},indent=2))
