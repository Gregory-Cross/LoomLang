"""Additional bound-source checks: basis health, reader label fault, prior nonbody scope."""
import pathlib,json,sys,collections,hashlib,re
q=pathlib.Path(sys.argv[1]);src=q/'inputs';out=q/'delivery';old=next((src/'dot-deliveries').glob('*0562*'));prior58=next((src/'dot-deliveries').glob('*0558*'))
sys.path[:0]=[str(out),str(old),str(prior58)]
import checker
sys.argv=[sys.argv[0],str(src),str(q/'work'),sys.argv[2]]
import panel0553 as panel,panel as original,reader,static_plus,nonbody
def h(b):return hashlib.sha256(b).hexdigest()
names=sorted({r[1] for r in json.loads((out/'first/NEW-FAULTS.json').read_text())})
for n in names:
 p=src/'compiler/m2/editions/E3/tests/documents'/f'{n}.json';raw=p.read_bytes()[:-1];d=json.loads(raw);b=panel.a1_emit.emit(raw,'production')[0]
 for o in ('ordinary','linked-exact'):
  st,actual=original.actual(raw,d,o);yes,rec=checker.examine(b,d,o)
  print('fault basis',n,o,st,yes,yes and rec==actual,flush=True)
 if n=='a-branch-variable-keeps-the-visit-of-its-own-analysis':
  m=reader.read(b,d);label=next(a[2] for r in m['rows'] for a in r['arms']);z=b.replace(json.dumps(label).encode(),b'"foreign.branch.b0"',1);assert b!=z
  print('actual-bound label mutation',n,h(b),h(z),checker.examine(z,d)[0],checker.examine(z,d)[1].decode(),flush=True)
counts=collections.Counter();rows=[]
for p in sorted((src/'compiler/m2/editions/E3/tests/documents').glob('*.json')):
 try:raw=p.read_bytes()[:-1];d=json.loads(raw)
 except Exception:continue
 if not panel.no_rules(d):continue
 try:b=panel.a1_emit.emit(raw,'production')[0]
 except Exception:continue
 try:reader.read(b,d);continue
 except Exception:pass
 try:m=nonbody.read(b,d)
 except Exception as e:
  counts['old outside']+=1;continue
 yes,rec=checker.examine(b,d);counts[m['kind'],yes]+=1;rows.append([p.stem,m['kind'],yes,rec.decode() if not yes else h(rec)])
print('nonbody dispositions',counts,flush=True)
(out/'NONBODY-DISPOSITIONS.json').write_text(json.dumps(rows,indent=2)+'\n')
