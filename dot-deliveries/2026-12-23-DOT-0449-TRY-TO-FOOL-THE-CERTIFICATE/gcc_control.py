import pathlib,subprocess,hashlib,json,tempfile,os
import checker
D=pathlib.Path(__file__).resolve().parent
s=(D/'whitespace_control.c').read_bytes()
v=s.replace(b'ticket loom_a1_tickets',b'ticket'+bytes([9])+b'   loom_a1_tickets')
assert checker.horizontal_shape(s.decode())==checker.horizontal_shape(v.decode())
rows=[]
# Compiler runs in the same pathname sequentially, not concurrently. Retain
# every status. This is synthetic and tests C preprocessing, not Loom.
with tempfile.TemporaryDirectory(dir=D.parent) as tmp:
 p=pathlib.Path(tmp); src=p/'control.c'; exe=p/'control.out'
 for name,b in [('original',s),('space-tab',v)]:
  src.write_bytes(b)
  z=subprocess.run(['gcc','-std=c11','-E','-P','control.c'],cwd=p,capture_output=True,timeout=10)
  # GCC may preserve horizontal formatting in preprocessed unexpanded body;
  # full preprocessor bytes are evidence only, not required equal.
  c=subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Werror','control.c','-o','control.out'],cwd=p,capture_output=True,timeout=10)
  o=subprocess.run(['./control.out'],cwd=p,capture_output=True,timeout=10) if c.returncode==0 else None
  rows.append({'name':name,'preprocess_exit':z.returncode,'preprocess_sha256':hashlib.sha256(z.stdout).hexdigest(),'compile_exit':c.returncode,'run_exit':o.returncode if o else None,'stdout':o.stdout.decode() if o else None})
assert rows[0]['run_exit']==rows[1]['run_exit']==0
assert rows[0]['stdout']==rows[1]['stdout']
(D/'GCC-CONTROL.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows))
