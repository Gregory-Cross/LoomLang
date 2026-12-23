from harness import *
from cases import *
def make(name,x,y,op):
 d=base(name);d['pool']={'input':x,'y':y};d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites={'r':['prim',op,['a','b']],'a':['local','d.x'],'b':['literal','y']});return d
ds=[make('reader-divzero',20,0,'divmod'),make('reader-xor',6,3,'xor'),make('reader-mul-hold',7,9,'mul')]
ds[2]['context']['schedule']=dict(after='hold',cause='integration',selection=['d','r',1])
for i,d in enumerate(ds):
 b=written(d);o='linked-exact' if i==1 else 'ordinary';fcntl.flock(lock,fcntl.LOCK_EX)
 try:a,rr=command([str(W/'ref/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],W,b,cap=30)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 for row in rr.splitlines():
  x=json.loads(row)
  if x.get('kind')=='private-event' and x.get('occurrence')=='r':
   print(json.dumps({'name':d['start'],'event_debit':x.get('event_debit'),'requested':x.get('requested'),'charge_pair':x.get('charge_pair'),'phase':x.get('phase'),'stream':a['sha256']}))
