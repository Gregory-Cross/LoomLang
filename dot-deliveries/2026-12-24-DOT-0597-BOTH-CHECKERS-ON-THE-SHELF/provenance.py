"""Compare candidate plan assignments against an independent source plan.
Plan-data only, no generated C execution or reading.
"""
from source_plan import build
from rule_reader import check
from plan_walk import certify

def verify(doc,candidate):
 expected=build(doc)
 for k in ('rows','roots','ids','params','formal','entry','binder','profile','subject','decl','choices','first','written','caps','ruled','groups','call_target'):
  check(candidate[k]==expected[k],'source-derived '+k)
 check({k:v[0] for k,v in candidate['bodies'].items()}=={k:v[0] for k,v in expected['bodies'].items()},'source-derived frame widths')
 return certify(candidate)
