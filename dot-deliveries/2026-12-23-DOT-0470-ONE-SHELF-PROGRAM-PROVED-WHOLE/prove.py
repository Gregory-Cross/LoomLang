import pathlib,json
d=pathlib.Path(__file__).resolve().parent
rs=[json.loads(s) for s in (d/'REFERENCE.jsonl').read_text().splitlines()]
# A proof about all grants for each concrete input, not only the tested grant;
# use previous reference price as a conjecture and kernel computation as check.
s=['import Shelf','namespace LoomE3.Card470','set_option maxRecDepth 100000','set_option maxHeartbeats 0']
for r in rs:
 i=r['i'];obs,price,_=r['observed'];v=obs['result'];w,c=price
 if v.startswith('shortest'):
  import re
  a,b=map(int,re.search('⟨(\\d+),(\\d+)⟩',v).groups());ret=f'(.case ⟨"shortest",1⟩ 0 (.tuple [.nat {a},.nat {b}]))'
 else:ret='(.case truth 0 .empty)'
 p='shelf' if i!=51 else 'badShelf';input=f'input{i}' if i<50 else 'plantInput'
 s.append(f'theorem whole{i} : Returns {p} {input} {ret} ⟨{w},{c}⟩ := by\n  apply returns_of_computed (n := 10000) (k := ⟨1000000,1000000⟩)\n  rfl\n#print axioms whole{i}')
s.append('end LoomE3.Card470')
# single files limit impact of timeouts; each theorem independently compiled
for i,body in enumerate(s[4:-1]):
 (d/f'Whole{i}.lean').write_text('\n'.join(s[:4]+[body,s[-1]])+'\n')
