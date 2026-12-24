"""Before/after emitted C: only the waiting restriction changed in emitter."""
import pathlib,sys,importlib.util,json,hashlib,collections,time
q=pathlib.Path(sys.argv[1]).resolve();t=q/'work/tree';sys.path.insert(0,str(t/'compiler/m2/machine'));import a1_emit,choices
before=q/'work/before/compiler/m2/machine/choices.py'
spec=importlib.util.spec_from_file_location('oldchoices',before);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
current=choices.waiting;count=collections.Counter();h=hashlib.sha256();t0=time.monotonic()
for ed in ('E3','E4'):
 items=[(p.name,p.read_bytes()) for p in sorted((t/f'compiler/m2/editions/{ed}/tests/documents').glob('*.json'))] if ed=='E3' else [(str(j),b) for j,b in enumerate((t/'compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().splitlines(keepends=True))]
 for name,b in items:
  try:choices.waiting=old.waiting;a=a1_emit.emit(b,'production')[0]
  except Exception:count[ed,'old refused']+=1;continue
  finally:choices.waiting=current
  try:z=a1_emit.emit(b,'production')[0]
  except Exception as e:count[ed,'new refused']+=1;print(ed,name,'new refused',type(e).__name__);continue
  count[ed,'same' if a==z else 'difference']+=1;h.update(hashlib.sha256(a).digest()+hashlib.sha256(z).digest())
  if a!=z:print(ed,name,'difference')
print('counts',sorted(count.items()),'pair digest',h.hexdigest(),'elapsed',time.monotonic()-t0,flush=True)
