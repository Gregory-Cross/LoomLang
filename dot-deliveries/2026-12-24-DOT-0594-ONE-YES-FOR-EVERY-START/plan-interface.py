"""Detached plan API: no actual body/diagnostic/C tokens supplied to writer.
Use only source-bound plan extraction for experiment. The producer must
ultimately export this independently of the image, not share the parser.
"""
from canonical_writer import write
from rule_reader import bind_source
from invariants import local_shape,plans,unscreened
from plan_walk import certify
def verified_plan(doc,m):
 bind_source(doc,m);m['source_parameters']={n:d['parameters'] for n,d in doc['program']['definitions'].items()}
 unscreened(m);local_shape(m,doc);plans(m);proof=certify(m)
 fields='rows roots ids params formal entry binder profile subject decl choices first written caps ruled groups source_parameters call_target'.split()
 result={k:m[k] for k in fields if k in m}
 result['bodies']={k:(v[0],None,None) for k,v in m['bodies'].items()}
 return result,proof
