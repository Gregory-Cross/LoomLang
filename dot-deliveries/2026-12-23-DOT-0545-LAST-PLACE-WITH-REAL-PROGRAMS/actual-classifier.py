'''Revisit 0542's frozen independent eligibility oracle on actual compiler's lowered manifest, no native build for this supplement.'''
import pathlib,sys,json,ast,collections,hashlib
q=pathlib.Path(__file__).resolve().parents[1];sys.path[:0]=[str(q/'stage/compiler/m2/machine'),str(q/'inputs/cloud-deliveries/2026-12-23-last-place-final/tools')];import a1_bundle,a1_emit,draw
p=next((q/'inputs/dot-deliveries').glob('*0542*'))/'classifier.py';source=p.read_text();funcs=[x for x in ast.parse(source).body if isinstance(x,ast.FunctionDef) and x.name in ('kids','oracle')];assert len(funcs)==2;ns={};exec(compile(ast.Module(body=funcs,type_ignores=[]),p.name,'exec'),ns)
result=collections.Counter();bad=[];digest=hashlib.sha256()
for seed in range(542,1542):
 d=draw.make(seed);expected=ns['oracle'](d)[3];result['programs']+=1;result['expected_sites']+=len(expected)
 try:
  raw=a1_emit.encode(d);m=a1_bundle.handed(raw);actual={(n.split('.',1)[0],n.split('.',1)[1],g) for _,_,n,g in m};result['actual_sites']+=len(actual);digest.update(json.dumps(m,separators=(',',':')).encode()+b'\n')
  if actual==expected:result['equal']+=1
  else:result['different']+=1;bad.append({'seed':seed,'extra':sorted(actual-expected),'missing':sorted(expected-actual)})
 except Exception as e:result['incomplete']+=1;bad.append({'seed':seed,'error':str(e)[:300]})
print(json.dumps({'counts':result,'differences':bad,'manifest_digest':digest.hexdigest()},indent=2))
