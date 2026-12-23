# Transplant existing fragment emitter and operator/call bodies, replace recursive control.
import pathlib,hashlib,json,sys
p=pathlib.Path(sys.argv[1]); old=next((p/'inputs/dot-deliveries').glob('*0406*'))/'corrected.py'
s=old.read_text(); bound=json.loads((p/'public-inputs.json').read_text()); r=next(x for x in bound['files'] if (p/'inputs'/x['path'])==old); assert hashlib.sha256(old.read_bytes()).hexdigest()==r['sha256']
dest=p/'delivery'; (dest/'base_model.py').write_bytes(old.read_bytes())
# Keep the exact primitive and call selection bodies, replace only recursive final call.
a=s[s.index('  if target:\n   f=self.defs[target]'):s.index("  src=dict(operands=frame['completed'])")]
a=a.replace('  if target:', '  if target:').replace('child_sites=children','child_sites=x[2]')
a=a.replace('   v,_,_=self.eval(target,b,na,e);return v,p,p','   self.jobs.append(dict(k="return_call",paid=p));self.jobs.append(dict(k="eval",d=target,o=b,a=na,env=e));return')
b=s[s.index("  src=dict(operands=frame['completed'])"):s.index(' def run(self):')]
b=b.replace('  return v,p,p','  self.result=[v,p,p]')
out='from base_model import *\n\nclass Operators(Run):\n def apply(self,d,o,a,frame,values,ready,target,t,x):\n'+a+b
(dest/'operators.py').write_text(out)
