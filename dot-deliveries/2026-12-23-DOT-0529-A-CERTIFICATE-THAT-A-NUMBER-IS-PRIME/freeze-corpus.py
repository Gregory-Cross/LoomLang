"""Reproduce the frozen corpus including original healthy controls; output stdout."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'examples/11-prime-certificate'))
import make_program as MP
from produce import raw
from panel import cases,mutants
rows=[]
for key,data,expected,kind,program in (*cases(),*mutants()):
    p=program or MP.build()
    rows.append(dict(key=key,data=data,expected=expected,kind=kind,program_sha256=hashlib.sha256(raw(p)).hexdigest()))
h=next(x['program_sha256'] for x in rows if x['kind']=='prime')
for x in rows[:]:
    if x['kind']=='mutant':rows.append(x|{'kind':'mutant-control','key':'control-'+x['key'],'program_sha256':h,'expected':'not-shown' if x['expected']=='prime' else 'prime'})
for x in rows:print(json.dumps(x,separators=(',',':')))
