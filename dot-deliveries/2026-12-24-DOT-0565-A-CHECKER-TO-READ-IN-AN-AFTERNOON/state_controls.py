"""Not source-text mutants: retained semantic-state controls and removed ghosts."""
import sys,pathlib,json
q=pathlib.Path(sys.argv[1]);src=q/'inputs';out=q/'delivery';old=next((src/'dot-deliveries').glob('*0562*'));sys.path[:0]=[str(out),str(old)]
import checker
sys.argv=[sys.argv[0],str(src),str(q/'work')]
import panel0553 as panel
d=panel.fresh_draw(0);raw=(json.dumps(d,separators=(',',':'))+'\n').encode();b=panel.a1_emit.emit(raw,'production')[0];m=checker.check_caps(checker.read_text(b,d),d)
class Fault(checker.Machine):
 def __init__(self,m,d,fault):super().__init__(m,d);self.fault=fault;self.hit=False
 def inv(self):
  if not self.hit:
   h=self.heap;active=list(h.tickets.values());f=self.fault
   if f in ('wrong holder','wrong activation','missing block') and active:
    x=active[0]
    if f=='wrong holder':x['holder']=('wrong',0)
    elif f=='wrong activation':x['act']+=1
    else:x['block']=max(h.blocks)+100
    self.hit=True
   elif f in ('producer nonpositive','producer beyond prefix') and self.sets:
    self.sets[-1]['positions'][0]=(0 if f=='producer nonpositive' else self.prefix+1,1,'bad',1);self.hit=True
   elif f in ('set overflow','position overflow') and self.sets:
    if f=='set overflow':self.sets.extend(dict(owner=-1,row=-1,positions=[]) for _ in range(self.m['caps'][1]+1))
    else:self.sets[-1]['positions'].extend([None]*(self.m['caps'][2]+1))
    self.hit=True
   elif f=='wrong logical ticket' and active and self.frames and self.frames[-1]['cells']:
    c=next(iter(self.frames[-1]['cells']));self.frames[-1]['cells'][c]=h.nextticket+1;self.hit=True
  return super().inv()
 def pay(self,f,i,price,args=()):
  if not self.hit and self.rows[i]['op']=='CALL' and self.fault in ('already assigned','wrong producer'):
   if self.fault=='already assigned':self.heap.get(args[0])['assigned']=True
   else:self.sets[-1]['positions'][0]=self.sets[-1]['positions'][-1]
   self.hit=True
  return super().pay(f,i,price,args)
for fault in ('refs+1','refs-1','wrong generation'):print(fault,'not applicable: physical ghost removed, runtime proof obligation remains')
for fault in ('wrong holder','wrong activation','missing block','producer nonpositive','producer beyond prefix','set overflow','position overflow','already assigned','wrong producer','wrong logical ticket'):
 x=Fault(m,d,fault)
 try:x.run();v='SURVIVED'
 except Exception as e:v=str(e)
 print(fault,x.hit,v);assert x.hit and v!='SURVIVED'
# Same prior 100k-tail text; public CLI's 2000-step bound deliberately refuses.
d=dict(batch='scale',start='tail100k',context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3a-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool={'u':1},admissions={'h':'u'},offered=['h'],grant={'W':100000,'C':0},declarations=[],selection=['d','call',1],builtin_pool=[],program=dict(entry='d',definitions={'d':dict(parameters=['p'],root='call',sites={'arg':['local','d.p'],'call':['call','d',['arg']]})}))
raw=(json.dumps(d,separators=(',',':'))+'\n').encode();b=panel.a1_emit.emit(raw,'production')[0];ok,res=checker.examine(b,d);print('prior 100k scale at default budget',len(b),ok,res.decode());assert not ok
