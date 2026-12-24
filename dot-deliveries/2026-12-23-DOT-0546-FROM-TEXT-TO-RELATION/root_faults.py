"""Post-reveal faults on three actual structural-positive controls."""
import json,sys,pathlib,hashlib
import corpus,read_root,source_bind
# Import only frozen mutation function AST, not old script execution.
import ast,re
p=pathlib.Path(__file__).with_name('faults.py')
m=ast.parse(p.read_text());ns={'re':re}
exec(compile(ast.Module(body=[x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='mutate'],type_ignores=[]),'mutations','exec'),ns)
mutate=ns['mutate'];r=corpus.root
rows=[]
for n in ('a-case-over-the-empty-tuple-of-the-document','a-choice-name-may-be-empty','Gap21-of-the-edition'):
 raw=(r/'compiler/m2/editions/E3/tests/documents'/(n+'.json')).read_bytes()[:-1];d=json.loads(raw)
 t=corpus.a1_emit.emit(raw,'production')[0];t=t.decode() if isinstance(t,bytes) else t
 assert read_root.parse(t)
 for k in range(10):
  try:z=mutate(t,k);assert z!=t
  except Exception as e:rows.append(dict(name=n,kind=k,decision='NOT RUN',reason=type(e).__name__));continue
  try:
   v=read_root.parse(z)
   try:a=source_bind.check(d,v);decision='source-check accepted' if a else 'source mismatch'
   except Exception as e:decision='STRUCTURAL/subject UNVERIFIED'
   reason=''
  except read_root.g.Outside as e:decision='reader OUTSIDE';reason=str(e)
  except read_root.g.Relation as e:decision='relation REJECT';reason=str(e)
  except Exception as e:decision='UNVERIFIED';reason=type(e).__name__
  rows.append(dict(name=n,kind=k,base_sha=corpus.h(t.encode()),mutant_sha=corpus.h(z.encode()),decision=decision,reason=reason))
print(json.dumps(rows,indent=2))
