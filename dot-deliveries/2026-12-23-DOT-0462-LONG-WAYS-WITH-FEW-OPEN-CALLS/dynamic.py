"""Finite model counter, not actual hardware stack telemetry. Reuse bound 0435's evaluator
for arithmetic and event formula; replace on-call bookkeeping only."""
import json,sys,pathlib
Q=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(next((Q/'inputs/dot-deliveries').glob('*0435*'))))
import checker as S
from counter import classify,bound
class Count(S.Model):
 def __init__(self,doc):
  super().__init__(doc,cap=2_000_000,secs=20)
  self.live=1;self.peak=1;self.jumps=0;self.ordinary=0;self.edges,self.reuse=classify(doc)
 def eval(self,name,i,e):
  s=self.doc['program']['definitions'][name]['sites'][i]
  if s[0]!='call':return super().eval(name,i,e)
  args=tuple(self.eval(name,x,e)for x in s[2]);self.pay('call.ordinary',1,0)
  if i in self.reuse[name]:
   self.jumps+=1
   return self.call(s[1],args)
  self.ordinary+=1;self.live+=1;self.peak=max(self.peak,self.live)
  try:return self.call(s[1],args)
  finally:self.live-=1
if __name__=='__main__':
 sys.setrecursionlimit(30000)
 for p in sys.argv[1:]:
  d=json.load(open(p));m=Count(d);r=m.run()
  print(json.dumps(dict(name=d['start'],static=bound(d),peak=m.peak,jumps=m.jumps,ordinary=m.ordinary,model=r),sort_keys=True),flush=True)
