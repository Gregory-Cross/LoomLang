"""Freeze selector errors in original campaign; replace unreachable predicates by logical alternatives.
No change to existing campaign or original counts.
"""
import sys, pathlib,json,mutations,hashlib
q=pathlib.Path(sys.argv[1]).resolve()
# New selectors 71..76, replacing 4,13,14,36,58,70 respectively.
mutations.FIELDS.update({
 71:('method','width','widths','reverse','compare width evidence swapped; replaces M04 absent ordinal'),
 72:('phase','Stage','slots','reverse','formation slots reversed; replaces M13 missing kind at same depth'),
 73:('phase','Stage','slots','empty','formation slot list erased; replaces M14 missing kind at same depth'),
 74:('phase','Stage','reference','zero','formation reference numeric zero; replaces M36 absent formed field'),
 75:('kind','pre-entry','start','remove','pre-entry start identity omitted; replaces M58 absent start_context'),
 76:('after','commit','outstanding_at_stop','null','postcommit outstanding null instead of zero; replaces R10 invariant no-op'),
})
rows=[]
for n in range(71,77):
 k,v,f,op,desc=mutations.FIELDS[n]
 rows.append(dict(id=n,predicate=[k,v],field=f,change=op,rule=desc))
(q/'delivery/SUPPLEMENT-FREEZE.json').write_text(json.dumps(rows,indent=2)+'\n')
(q/'delivery/SUPPLEMENT-FREEZE.sha256').write_text(hashlib.sha256((q/'delivery/SUPPLEMENT-FREEZE.json').read_bytes()).hexdigest()+'\n')
# same run implementation, same already-built dispatch code but new Fault module supports added selectors.
raw=(q/'delivery/run.py').read_text().replace('for n in range(71):','for n in range(71,77):').replace("donepath=d/'TESTS.jsonl'","donepath=d/'SUPPLEMENT.jsonl'")
exec(compile(raw,'supplement-run','exec'))
