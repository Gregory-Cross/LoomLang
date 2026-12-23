from panel import *
# Independent supplement: repaired rule binder naming and coverage of shared reads/analysis.
def run():
 for i,d in enumerate(seven(1000)):
  if i%4!=3:continue
  d['start']+='-rule-r1';f=d['program']['definitions']['f']['sites']
  f['a']=['local','f.r0.u'];f['b']=['local','f.r0.v'];d['context']['schedule']='no-external-interruption'
  yield d
for d in run():
 for o in ('ordinary','linked-exact'):print(json.dumps(trial(d,o)),flush=True)
