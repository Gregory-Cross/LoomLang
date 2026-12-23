"""Synthetic counter state controls, not complete admitted starts."""
import pathlib,json,hashlib
from run import module,mutants,read_docs,bounded
P=pathlib.Path(__file__).resolve().parent;raw=next(b for g,n,b,_ in read_docs()if n=='hold-entry')
d=json.loads(raw);d['context']['schedule']='no-external-interruption';d['selection']=['d','r',1];d['grant']={'W':1000000,'C':1000000}
m=module(compile(mutants.SRC,'model-mutant','exec'));r=m.Run(d,'ordinary')
# Pure visit method step, actual source from bound page-evaluator, no prefix replay.
for i in range(65536):val=r.visit('d','r')
assert val==65536 and r.vis['d','r']==65536
# Actual event and counter updates seeded close to threshold. The seed is NOT a legal execution history.
r=m.Run(d,'ordinary');r.n=65535
v=r.vs['x'];paid=r.event('d','r',1,'local',dict(reference=v.r,binder='d.p',bound_by_commit=1),1,0,dict(reference=v.r))
assert paid['commit_ordinal']==65536
print(json.dumps(dict(visit_count=val,visit_mod16=val&65535,synthetic_event_commit=paid['commit_ordinal'],synthetic_mod16=paid['commit_ordinal']&65535,full_document='NOT RUN')))
