import sys,json,importlib.util,pathlib
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('rr',D/'run-reference.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
for row in json.loads((D/'READER-PANEL.json').read_text()):
 o=r.exec_one(row,row['grant']);o['reader']=row['reader'];o['match']=o['returned']==row['expected'] and not o['stop'] and o['exit']==0;print(json.dumps(o),flush=True)
