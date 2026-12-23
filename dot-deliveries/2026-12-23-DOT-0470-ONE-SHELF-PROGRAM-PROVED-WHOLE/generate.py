import json,pathlib,importlib.util,hashlib
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery'; shelf=next((q/'inputs/dot-deliveries').glob('*0408*/examples'))
s=importlib.util.spec_from_file_location('adapter',shelf/'run.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
template=json.loads((shelf/'09-shortest-walk/program.json').read_text())
def val(v):
 if type(v)==int:return f'(.nat {v})'
 if len(v)==4 and v[0]=='case':return f'(.case {choice(v[1])} {v[2]} {val(v[3])})'
 return '(.tuple ['+', '.join(map(val,v))+'])'
counts=dict(template['declarations']);counts.update(truth=2,option=2,order=3)
def choice(n):return f'⟨{json.dumps(n)}, {counts[n]}⟩'
pool=template['pool']
def decode(k):
 v=pool[k]
 if type(v)==int:return v
 if v[0]=='tuple': return tuple(map(decode,v[1]))
 return ('case',v[1],v[3],decode(v[4]))
defs=template['program']['definitions'];names=list(defs)
def expr(n,o,scope,mut=False):
 node=defs[n]['sites'][o];op=node[0];s=f'⟨"{n}", "{o}"⟩'
 if mut and (n,o)==('finiteEdge','s056'):return f'(.lit {s} {val(decode("true"))})'
 E=lambda x:expr(n,x,scope,mut)
 L=lambda xs:'['+', '.join(map(E,xs))+']'
 if op=='local':z=f'loc {s} {scope.index(node[1])}'
 elif op=='literal':z=f'lit {s} {val(decode(node[1]))}'
 elif op=='let':z=f'letIn {s} {E(node[1])} {expr(n,node[2],[n+"."+o]+scope,mut)}'
 elif op=='call':z=f'call {s} {names.index(node[1])} {L(node[2])}'
 elif op=='tuple':z=f'tup {s} {L(node[1])}'
 elif op=='case':z=f'cas {s} {choice(node[1])} {node[2]} {E(node[3])}'
 elif op=='case_of':
  arms='['+', '.join(f'({j}, {expr(n,b,[n+"."+o+".b"+str(i)]+scope,mut)})' for i,(j,b) in enumerate(node[3]))+']'
  z=f'caseOf {s} {E(node[1])} {choice(node[2])} {arms} '+('none' if node[4] is None else f'(some {E(node[4])})')
 elif op=='prim':z=f'prim {s} .{node[1]} {E(node[2][0])} {E(node[2][1])}'
 elif op=='get':z=f'get {s} {E(node[1])} {E(node[2])}'
 elif op=='length':z=f'len {s} {E(node[1])}'
 else:raise Exception(node)
 return '(.'+z+')'
code=['import LoomE3.Rules','namespace LoomE3.Card470']
for n,x in defs.items():
 code.append(f'def d_{n} : Def := ⟨"{n}", {len(x["parameters"])}, .plain {expr(n,x["root"],[n+"."+p for p in x["parameters"]])}⟩')
code.append('def shelf : Program := ⟨['+', '.join(choice(k) for k,_ in template['declarations'])+'], ['+', '.join('d_'+n for n in names)+f'], {names.index("check")}⟩')
code.append('def d_badEdge : Def := ⟨"finiteEdge", 4, .plain '+expr('finiteEdge',defs['finiteEdge']['root'],['finiteEdge.'+p for p in defs['finiteEdge']['parameters']],True)+'⟩')
code.append('def badShelf : Program := ⟨shelf.declared, ['+', '.join('d_badEdge' if n=='finiteEdge' else 'd_'+n for n in names)+'], shelf.entry⟩')
code.append('theorem admitted : shelf.admitted = true := by decide')
starts=[]; inputs=[];expected=[]
for w in range(25):
 for p in (w,w+1):
  x={'data':{'question':{'n':2,'s':1,'t':2,'edges':[[1,2,w]],'claim':'distance','distance':p},'evidence':{'S':[1,1],'T':[1,1],'P':[0,p],'path':[1]}},'grant':{'W':1000000,'C':1000000}}
  r,raw,_=a.make_start(template,'shortest',x); starts.append(raw); inputs.append(a.adapt('shortest',x['data'])[0]);expected.append({'w':w,'p':p,'result':f'shortest.0(⟨{w},0⟩)' if p==w else 'truth.0(⟨⟩)'})
x={'data':{'question':{'n':2,'s':1,'t':2,'edges':[[1,2,1],[1,2,2]],'claim':'distance','distance':2},'evidence':{'S':[1,1],'T':[1,1],'P':[0,2],'path':[2]}},'grant':{'W':1000000,'C':1000000}}
r,raw,_=a.make_start(template,'shortest',x)
bad=json.loads(json.dumps(r));sites=bad['program']['definitions']['finiteEdge']['sites'];sites['s056']=['literal','true']
# delete now-unreachable descendants of the replaced inequality site
for k in [k for k in sites if 57<=int(k[1:])<=69]:del sites[k]
bad['start']='badEdge-plant'; bad['context']['program']='badEdge-plant'
(d/'PLANT.jsonl').write_bytes(raw+b'\n'+a.raw(bad)+b'\n')
code.append('def plantInput : Value := '+val(a.adapt('shortest',x['data'])[0]))
for i,v in enumerate(inputs):code.append(f'def input{i} : Value := '+val(v))
code.append('end LoomE3.Card470')
(d/'Shelf.lean').write_text('\n'.join(code)+'\n')
(d/'STARTS.jsonl').write_bytes(b'\n'.join(starts)+b'\n')
(d/'EXPECTED.json').write_text(json.dumps(expected,indent=2)+'\n')
