'''Ten exact 0542 helper mutations in actual generated Linux programs from four kept starts.
No full Windows kept harness/gate claim.'''
import pathlib,sys,json,ast,re,hashlib,collections,subprocess
q=pathlib.Path(__file__).resolve().parents[1];import lab_linux as lab
p=next((q/'inputs/dot-deliveries').glob('*0542*'))/'helper-faults.py';tree=ast.parse(p.read_text());m=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='M' for t in n.targets));M=ast.literal_eval(m.value)
starts={x['name']:x['start'] for x in json.loads((q/'stage/compiler/m2/development/a1_hand.json').read_text())};names=['by-rules','waits','bare-none','at-the-limit','hundred'];assert all(n in starts for n in names)
for label,fn,a,b in [('healthy','','','')]+[m for m in M if m[0] in ('carry-nonempty-spare','hand-holder-first','hand-no-clear','hand-no-assigned-check','receive-wrong-payer')]:
 out=[]
 for name in names:
  raw=lab.data_of(starts[name]);made=lab.texts(raw)
  if label!='healthy':
   s=made['m1_runtime.c'].decode();start=re.search(r'^(?:bool|void) '+fn+r'\(',s,re.M).start();end=s.index('\n}',start)+2;f=s[start:end];assert f.count(a)==1,(label,a);made['m1_runtime.c']=(s[:start]+f.replace(a,b)+s[end:]).encode()
  at=q/'work'/'fault-active'
  try:
   lab.image(made,at)
   for obs in lab.BOTH:
    w=lab.evaluated(raw,obs,seconds=20);g=lab.run(at,raw,obs,seconds=20);v=lab.judge(w,g);out.append({'start':name,'observer':obs,'verdict':v,'exits':[w[0],g[0]],'bytes':[len(w[1]),len(g[1])],'sha256':[hashlib.sha256(x[1]).hexdigest() for x in (w,g)]})
  except (RuntimeError,ValueError,subprocess.TimeoutExpired) as e:out.append({'start':name,'verdict':'BUILD/RUN ERROR','error':str(e)[:150]})
  finally:at.unlink(missing_ok=True)
 # distinguish detected output/refusal/cleanup from mere timeout or build error
 print(json.dumps({'fault':label,'offers':out},separators=(',',':')),flush=True)
