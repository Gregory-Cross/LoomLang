"""Standing source audit; conservative exact literal census. No compiler deps.
Usage: python -B profile_inventory.py SOURCE_DIR
Fails if row case spelling/operation list changes, new pair literal appears anywhere,
or a previously named digest route changes. Indirect dynamic profiles need review.
"""
import pathlib,re,sys,json
P=pathlib.Path(sys.argv[1])
expected={
'a3b-pair':['entry','local','literal','call','let','tuple','case','add','sub','compare','get','length','analysis','rule-selection'],
'a3a-pair':['entry','local','literal','call','let','tuple','case','add','sub','compare','get','length'],
'a2-pair':['entry','local','literal','call','let','tuple','add','sub','get','length'],
'a2-tuple-pair':['entry','local','literal','call','let','tuple'],
'b2-pair':['entry','local','literal'],
'b3-pair':['entry','local','literal','call','let'],
'b8-pair':['entry','local','literal','let','tuple','case','analysis','divmod','compare'],
'b11-pair':['entry','local','literal','tuple','case','add','get','length'],
'b4-pair':['entry','local','literal','call','let','tuple','case','analysis'],
'b13-pair':['entry','local','literal','call','let','sub'],
'a1-add-pair':['entry','local','literal','call','let','sub','add']}
def scan(texts):
 p=texts['program.ml'];g=texts['resolved_graph.ml']
 m=re.search(r'^let rows = function\n(.*?)^  \| _ -> \[\]',p,re.M|re.S)
 assert m,'program rows syntax changed'
 got={}
 for line in m[1].splitlines():
  q=re.fullmatch(r'  \| "([^"]+)" -> \[(.*)\]',line)
  assert q,line
  label=q[1];assert label not in got,label
  got[label]=re.findall(r'"([^"]+)"',q[2])
 assert got==expected, ('row-map change',got)
 locations={}
 for fn,t in texts.items():
  for i,line in enumerate(t.splitlines(),1):
   for val in re.findall(r'"([a-z0-9][a-z0-9-]*-pair)"',line):
    locations.setdefault(val,[]).append([fn,i])
 assert set(locations)==set(expected)|{'sub-pair','source-pair'},('new/missing pair literal',set(locations))
 gtable=g.split('let rows descriptor = match descriptor with',1)[1].split('let permitted',1)[0]
 ds=re.findall(r'"([0-9a-f]{64})"',gtable)
 assert ds==['c329f863a3612d9bc09869ec47726c4fbe20101f70f190af75eb635b209a5608','ca2932e7f3c4b6ad6a17e9455b6a72bc7522de1cd964f7cc5b8ac04dd94ce7e6'],ds
 return dict(rows=got,locations=locations,graph_digests=ds)
texts={f.name:f.read_text() for f in P.glob('*.ml')}
res=scan(texts)
for kind,changed in [
 ('new profile arbitrary name',texts['program.ml'].replace('let rows = function\n','let rows = function\n  | "fresh" -> ["entry"]\n',1)),
 ('new pair literal outside rows',texts['program.ml']+'\nlet new_profile = "future-pair"\n'),
 ('removed row',texts['program.ml'].replace('  | "b2-pair" -> ["entry"; "local"; "literal"]\n','',1))]:
 try:scan({**texts,'program.ml':changed})
 except AssertionError: print(kind+': refused',file=sys.stderr)
 else:raise AssertionError(kind)
print(json.dumps(res,indent=2))
