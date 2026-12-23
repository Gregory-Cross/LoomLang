"""Exact prior desk edit paths; prepare files only, no subprocess."""
import json,pathlib
p=pathlib.Path('q0413/shelf/examples');out=pathlib.Path('q0413/practice');out.mkdir()
edits={
'01-add-and-budget':(['data'],4),'02-larger-number':(['data'],6),'03-recursive-sum':(['data'],2),'04-tuple-sum':(['data',1],4),'05-first-rule':(['data','payload'],8),'06-double-witness':(['data',0],5),'07-total-witness':(['data',0,1],4),'08-prime-proof-tree':(['data','question','n'],8),'09-shortest-walk':(['data','question','distance'],3),'10-pell-least-solution':(['data','question','x'],4),'11-planar-triangle':(['data','evidence','faces',0,2],5),'12-irreducible-polynomial':(['data','question','coefficients',0],4),'13-code-distance':(['data','question','G',0,0],0)}
for name,(path,value)in edits.items():
 d=json.loads((p/name/('input-2.json'if name.startswith(('02','03','04'))else'input-1.json')).read_text())
 x=d
 for k in path[:-1]:x=x[k]
 x[path[-1]]=value
 (out/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
