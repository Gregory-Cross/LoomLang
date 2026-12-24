"""Frozen independent counter fault operators. Compare all abstract records."""
import count,panel,json,hashlib
from count import Count
def reach(self,mode):
 work=[v for f in self.frames for v in f.slots.values()];seen=set();total=0
 while work:
  v=work.pop()
  key=repr(v) if mode=='merge' else v
  if mode!='duplicate' and key in seen:continue
  seen.add(key)
  total+=v.cells if mode!='input' or v.formed else (count.bits(v.data) if v.kind=='nat' else len(v.data)+1 if v.kind=='tuple' else 2)
  if mode!='shallow':work.extend(v.children)
 return total,len(self.frames)+sum(len(f.slots) for f in self.frames[:-1])
class Duplicate(Count):
 def size(self):return reach(self,'duplicate')
class Merge(Count):
 def size(self):return reach(self,'merge')
class Shallow(Count):
 def size(self):return reach(self,'shallow')
class Input(Count):
 def size(self):return reach(self,'input')
class Running(Count):
 def size(self):
  a,b=super().size();return a,b+(len(self.frames[-1].slots) if self.frames else 0)
class NoSuspended(Count):
 def size(self):
  a,b=super().size();return a,len(self.frames)
class TailCall(Count):
 def eval(self,n,s,e,last=False):
  if self.defs[n]['sites'][s][0]=='call':last=False
  return super().eval(n,s,e,last)
class DivZeroFree(Count):
 def event(self,d,s,k,w,c,g=None):
  if k=='divmod' and c==3:c=0
  return super().event(d,s,k,w,c,g)
class EqualRefuse(Count):
 def event(self,*a,**kw):
  old=self.L
  if old is not None:self.L-=1
  try:return super().event(*a,**kw)
  finally:self.L=old
class CommitOnly(Count):
 def event(self,*a,**kw):
  old=self.peak
  try:return super().event(*a,**kw)
  except count.End:
   if self.events[-1]['check'] and self.events[-1]['check']['affordable'] and not self.events[-1]['paid']:self.peak=old
   raise
M=[Duplicate,Merge,Shallow,Input,Running,NoSuspended,TailCall,DivZeroFree,EqualRefuse,CommitOnly]
def signature(z):return(z.events,z.peak,z.paid,z.end)
if __name__=='__main__':
 import pathlib
 out=pathlib.Path('.');chosen={};hits={};allhits={m.__name__:0 for m in M}
 for i in range(5000):
  d=panel.draw(i);ref=signature(Count(d).run())
  bad=[]
  for m in M:
   try:r=signature(m(d).run())
   except Exception:continue # exception isn't counted as semantic difference
   if r!=ref:bad.append(m.__name__);allhits[m.__name__]+=1
  new=[x for x in bad if x not in hits]
  if new:
   chosen[i]=d
   for x in new:hits[x]=i
   print(i,'new',new,'all',bad)
  if len(hits)==len(M):break
 print('examined',i+1,'selected',len(chosen),'covered',hits,'hit counts',allhits)
 (out/'TESTS.json').write_text(json.dumps(chosen,indent=2)+'\n')
 assert len(hits)==len(M) and len(chosen)<=40
