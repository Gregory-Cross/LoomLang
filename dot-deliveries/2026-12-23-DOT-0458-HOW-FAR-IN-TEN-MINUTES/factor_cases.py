import json,pathlib,sys,hashlib
q=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(next((q/'inputs/dot-deliveries').glob('*0435*'))))
import checker as S
import run as R
d=q/'generated';meta=json.loads((d/'MANIFEST.json').read_text())
chain=R.chain()[0][50][0]
p={}
for i,(n,k,a) in enumerate(chain):
 if len(str(n)) in (17,33):p[len(str(n))]=[chain[:i+1],n]
for a,b in ((17,17),(17,33)):
 x,y=p[a],p[b];v=[x[1]*y[1],x[1],y[1],x[0],y[0]];assert R.oracle('factor',v)
 name='factor'+str(len(str(v[0])))+'-prefix';prog=S.Program('a4-pair');prog.factor();doc=prog.document(v,name);doc['batch']='DOT0458';raw=S.enc(doc)
 (d/(name+'.json')).write_bytes(raw);meta.append(dict(name=name,start_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 print(name)
(d/'MANIFEST.json').write_text(json.dumps(meta,indent=2)+'\n')
