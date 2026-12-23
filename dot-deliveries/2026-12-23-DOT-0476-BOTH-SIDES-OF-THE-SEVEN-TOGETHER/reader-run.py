from panel import *
def make(name,x,y,op):
 d=base(name);d['pool']={'input':x,'y':y};d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites={'r':['prim',op,['a','b']],'a':['local','d.x'],'b':['literal','y']});return d
docs=[make('reader-divzero',20,0,'divmod'),make('reader-xor',6,3,'xor'),make('reader-mul-hold',7,9,'mul'),limit('reader-shl-width',8000000),limit('reader-shl-capacity')]
docs[2]['context']['schedule']=dict(after='hold',cause='integration',selection=['d','r',1])
for i,d in enumerate(docs):print(json.dumps(trial(d,'linked-exact' if i==1 else 'ordinary')),flush=True)
