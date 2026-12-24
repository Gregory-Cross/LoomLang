"""Independent written-name tree oracle. The cases use valid document grammar, not arbitrary parser strings."""
import pathlib,json,sys
Q=pathlib.Path(__file__).resolve().parent
W=pathlib.Path(sys.argv[1])
def st(s):return json.dumps(s,ensure_ascii=False)
def seq(xs):return '['+', '.join(xs)+']'
def nat(n):return f'(.nat {n})'
def choice(n):return f'⟨{st(n)}, {choices[n]}⟩'
def value(label):
 v=pool[label]
 if isinstance(v,int):return nat(v)
 if v[0]=='case':return f'(.case {choice(v[1])} {v[3]} {value(v[4])})'
 if v[0]=='tuple':return f'(.tuple {seq(map(value,v[1]))})'
 raise ValueError(v)
def patt(p):
 if p[0]=='var':return '.var',[p[1]]
 if not p[3]:return f'(.con0 {choice(p[1])} {p[2]})',[]
 pp,xs=patt(p[3][0]);return f'(.con1 {choice(p[1])} {p[2]} {pp})',xs
def resolve(d,o,scope):
 site=f'⟨{st(d)},{st(o)}⟩'
 n=defs[d]['sites'][o]; typ=n[0]
 if typ=='local':
  assert scope.count(n[1])==1
  i=scope.index(n[1]); lookups.append([d,o,n[1],scope,i])
  return f'(.loc {site} {i})'
 if typ=='literal':return f'(.lit {site} {value(n[1])})'
 if typ=='let':return f'(.letIn {site} {resolve(d,n[1],scope)} {resolve(d,n[2],[d+"."+o,*scope])})'
 if typ=='call':
  i=list(defs).index(n[1]);assert len(n[2])==len(defs[n[1]]['parameters'])
  calls.append([d,o,n[1],i]);return f'(.call {site} {i} {seq(resolve(d,a,scope) for a in n[2])})'
 if typ=='prim':return f'(.prim {site} .{n[1]} {resolve(d,n[2][0],scope)} {resolve(d,n[2][1],scope)})'
 if typ=='case':return f'(.cas {site} {choice(n[1])} {n[2]} {resolve(d,n[3],scope)})'
 if typ=='case_of':
  subject=resolve(d,n[1],scope)
  arms=seq(f'({tag},{resolve(d,a,[d+"."+o+".b"+str(i),*scope])})' for i,(tag,a) in enumerate(n[3]))
  els='none' if n[4] is None else f'(some {resolve(d,n[4],scope)})'
  return f'(.caseOf {site} {subject} {choice(n[2])} {arms} {els})'
 raise ValueError(n)
panel={}; expected=json.loads((Q/'EXPECTED.json').read_text())
for ed in (3,4):
 code=[f'import LoomE{ed}.Decode',f'open LoomE{ed}', 'set_option maxRecDepth 100000','set_option maxHeartbeats 10000000',
 '''def compareDoc (label text : String) (want : Program) (answer : Nat) : IO Unit := do
  match Decode.document text with
  | .error _ => IO.println s!"{label} document error"
  | .ok d =>
    if !d.grounds.isEmpty then IO.println s!"{label} grounds {d.grounds.length}" else
    match d.start with
    | .error _ => IO.println s!"{label} no start"
    | .ok s =>
      let graphOK := reprStr s.program == reprStr want
      match runFor s.program s.schedule 1000 (start s.input s.allowance) with
      | none => IO.println s!"{label} graph={graphOK} incomplete"
      | some o =>
        let ok := match o.result with
          | .returned (.nat n) => n == answer
          | _ => false
        let paid := total o.trace
        IO.println s!"{label} graph={graphOK} result={ok} paid={paid.W},{paid.C} events={o.trace.length}"''']
 for doc in sorted((Q/'documents').glob(f'*-{ed}.json')):
  raw=doc.read_text(); d=json.loads(raw); defs=d['program']['definitions'];choices=d['declarations'];pool=d['pool'];lookups=[];calls=[]; ds=[]
  for name,definition in defs.items():
   params=definition['parameters']
   if 'root'in definition:body=f'(.plain {resolve(name,definition["root"],[name+"."+param for param in params])})'
   else:
    rules=[]
    for i,r in enumerate(definition['rules']):
     ps=[patt(p) for p in r['patterns']]
     xs=[x for _,names in ps for x in names]
     assert len(xs)==len(set(xs))
     body=resolve(name,r['body'],[f'{name}.r{i}.{x}' for x in xs])
     rules.append(f'⟨{seq(p for p,_ in ps)},{body}⟩')
    body=f'(.ruled {seq(rules)})'
   ds.append(f'⟨{st(name)}, {len(params)}, {body}⟩')
  pr=f'⟨{seq(choice(n) for n in choices)}, {seq(ds)}, {list(defs).index(d["program"]["entry"])}⟩'
  panel[doc.stem]={'locals':lookups,'calls':calls,'entry':list(defs).index(d['program']['entry'])}
  code.append(f'#eval compareDoc {st(doc.stem)} {st(raw)} {pr} {expected[doc.stem]["result"]}')
 p=Q/f'Panel{ed}.lean';p.write_text('\n'.join(code)+'\n');(W/f'src/reference/lean/E{ed}'/p.name).write_text(p.read_text())
(Q/'EXPECTED-LOOKUPS.json').write_text(json.dumps(panel,indent=2)+'\n')
