"""A separately frozen positive exact-difference question replaces the omitted unmatched route."""
import importlib.util,json,hashlib,sys
from pathlib import Path
EX=Path(sys.argv[1]);D=Path(sys.argv[2])
s=importlib.util.spec_from_file_location('bound_adapter',EX/'run.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
t=json.loads((EX/'07-exact-difference/program.json').read_text());data=[17,6];name='shelf-07-positive-supplement'
d,_,_=m.make_start(t,'value',{'data':data,'grant':{'W':10_000_000,'C':10_000_000}})
d['context']['descriptors']['profile']='a4-pair';d['batch']='hold665';d['start']=name
b=json.dumps(d,separators=(',',':')).encode();(D/(name+'.json')).write_bytes(b)
f={'name':name,'family':'07-exact-difference','data':data,'expected':11,'start_sha256':hashlib.sha256(b).hexdigest()}
(D/'SUPPLEMENT.json').write_text(json.dumps([f],separators=(',',':'))+'\n')
