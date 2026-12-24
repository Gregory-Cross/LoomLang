"""Reconstruct exact public selection and visitor follow-up starts."""
import sys,pathlib,json,hashlib,importlib.util
Q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
z=json.loads((Q/'delivery/SELECTION-STARTS.json').read_text())
p=T/'starts/binary-4-sat.json';b=p.read_bytes();assert H(b)==z['original_sha']
d=json.loads(b);assert d['selection']==['main','s0',1] and d['program']['definitions']['main']['sites']['s0'][0]=='case_of'
d['selection']=['main','entry',1]
b=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();assert H(b)==z['corrected_sha']
(T/'starts/binary-4-sat-entry.json').write_bytes(b)
s=importlib.util.spec_from_file_location('shelf',T/'examples/run.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
p=T/'examples/15-divisible-by-three';t=json.load(open(p/'program.json'));x=json.load(open(p/'input-1.json'));r=next(y for y in json.load(open(T/'examples/catalogue.json')) if y['name']=='15-divisible-by-three')
_,b,_=m.make_start(t,r['kind'],x,r.get('profile','a3b-pair'))
assert H(b)=='4fa0852d5f219b3040f82da1a1d4c2ae3b7b0e527747f02327ea7ee848a37917'
(T/'starts/reader-15.json').write_bytes(b)
print('Both independently bound supplement starts reconstructed.')
