import sys,pathlib,importlib.util,json,hashlib
from reader_cases_stub import base
from judge import judge as old
f=pathlib.Path(__file__).resolve().parent/'judge-r3.py';sp=importlib.util.spec_from_file_location('r3',f);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
d=base();d['start']='offered-100002-grounds';k='x'
for i in range(50001):
 a='bad'+str(i);d['pool'][a]=['case','missing',1,1,k];k=a
d['admissions']['h']=k;b=json.dumps(d,separators=(',',':')).encode()
x=old(b);y=m.judge(b);print(json.dumps(dict(start_sha=hashlib.sha256(b).hexdigest(),start_bytes=len(b),old=x['kind'],new=y['kind'],new_count=y.get('count'),visits=50002,expected_count=100002)))
