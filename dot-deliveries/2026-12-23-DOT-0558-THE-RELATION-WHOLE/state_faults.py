"""Abstract-state faults, NOT altered C or previously accepted text. Old model has no such fields."""
import collections,json,pathlib,sys
import panel0553 as panel,reader,static_plus,machine,machine0553
q=panel.root;out=panel.out;d=panel.fresh_draw(0);raw=(json.dumps(d,separators=(',',':'))+'\n').encode();b=panel.a1_emit.emit(raw,'production')[0];m=static_plus.check(reader.read(b,d),d);assert machine0553.Machine(m,d).run();assert machine.Machine(m,d).run()
class Fault(machine.Machine):
 def __init__(self,m,d,fault):super().__init__(m,d);self.fault=fault;self.hit=False
 def inv(self):
  if not self.hit:
   h=self.heap;active=list(h.tickets.values());f=self.fault
   if f in ('refs+1','refs-1') and active:
    x=h.blocks[active[0]['block']];x['refs']+=(1 if f=='refs+1' else -1);self.hit=True
   elif f in ('wrong holder','wrong generation') and active:
    x=active[0];x['holder']=('wrong',0) if f=='wrong holder' else x['holder'];x['gen']+=int(f=='wrong generation');self.hit=True
   elif f in ('wrong activation','missing block') and active:
    x=active[0]
    if f=='wrong activation':x['act']+=1
    else:x['block']=max(h.blocks)+100
    self.hit=True
   elif f in ('producer nonpositive','producer beyond prefix') and self.sets:
    self.sets[-1]['positions'][0]=(0 if f=='producer nonpositive' else self.prefix+1,1,'bad',1);self.hit=True
   elif f in ('set overflow','position overflow') and self.sets:
    if f=='set overflow':self.sets.extend(dict(owner=-1,row=-1,positions=[]) for _ in range(self.m['caps'][1]+1))
    else:self.sets[-1]['positions'].extend([None]*(self.m['caps'][2]+1))
    self.hit=True
  return super().inv()
 def pay(self,f,i,price,args=()):
  if not self.hit and self.rows[i]['op']=='CALL' and self.fault in ('already assigned','wrong producer'):
   if self.fault=='already assigned':self.heap.get(args[0])['assigned']=True
   else:self.sets[-1]['positions'][0]=self.sets[-1]['positions'][-1]
   self.hit=True
  return super().pay(f,i,price,args)
results=[]
for fault in ('refs+1','refs-1','wrong holder','wrong generation','wrong activation','missing block','producer nonpositive','producer beyond prefix','set overflow','position overflow','already assigned','wrong producer'):
 x=Fault(m,d,fault)
 try:x.run();v='SURVIVED'
 except Exception as e:v=str(e)
 results.append((fault,x.hit,v))
print(json.dumps(results,indent=2));assert all(hit and v!='SURVIVED' for _,hit,v in results)
