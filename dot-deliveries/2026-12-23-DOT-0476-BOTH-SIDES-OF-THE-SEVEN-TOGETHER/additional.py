from panel import *
# Independent supplement: repaired rule binder naming and coverage of shared reads/analysis.
def run():
 for i,d in enumerate(seven(1000)):
  if i%4!=3:continue
  d['start']+='-rule-r1';f=d['program']['definitions']['f']['sites']
  f['a']=['local','f.r0.u'];f['b']=['local','f.r0.v'];d['context']['schedule']='no-external-interruption'
  yield d
 for i,op in enumerate(['and','or','xor','shl','shr','mul','divmod']):
  for kind in ['shared','computed-zero','constant-zero','analysis']:
   d=base(f'{kind}-{op}');d['pool']={'input':2,'zero':0,'one':1};s={'a':['local','d.x'],'b':['local','d.x'],'r':['prim',op,['a','b']]}
   if kind=='computed-zero':s.update(b=['prim','sub',['c','e']],c=['literal','one'],e=['literal','one'])
   if kind=='constant-zero':s['b']=['literal','zero']
   if kind=='analysis':s.update(b=['case_of','c','truth',[[0,'e'],[1,'f']],None],c=['case','truth',1,'g'],g=['literal','one'],e=['literal','zero'],f=['local','d.b.b1'])
   d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites=s)
   yield d
for d in run():
 for o in ('ordinary','linked-exact'):print(json.dumps(trial(d,o)),flush=True)
