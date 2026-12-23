import json,pathlib,sys,hashlib
q=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(next((q/'inputs/dot-deliveries').glob('*0435*'))))
import checker as S
import run as R
d=q/'generated';meta=json.loads((d/'MANIFEST.json').read_text())
def emit(name,p,data):
 doc=p.document(data,name);doc['batch']='DOT0458';raw=S.enc(doc)
 (d/(name+'.json')).write_bytes(raw)
 meta.append(dict(name=name,start_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
chain=R.chain()[0][50][0]
for i,(n,k,a) in enumerate(chain):
 if len(str(n)) not in (3,5,9,17,33):continue
 v=[chain[:i+1],n];assert R.oracle_prime(v)
 p=S.Program('a4-pair');p.prime();emit('prefixprime'+str(len(str(n))),p,v)
for n in (63,64,65):
 p=S.Program('a4-pair')
 x=S.V('x');p.d('go','x',S.Eq(x,S.L(0),S.L(0),S.Add(S.C('go',S.Sub(x,S.L(1))),S.L(1))))
 p.d('entrypoint','x',S.C('go',x))
 emit('nontail'+str(n),p,n)
p=S.Program('a4-pair');x=S.V('x');acc=S.V('acc')
p.d('go','x acc',S.Eq(x,S.L(0),acc,S.C('go',S.Sub(x,S.L(1)),S.Add(acc,S.L(1)))))
p.d('entrypoint','x',S.C('go',x,S.L(0)));emit('tail65',p,65)
(d/'MANIFEST.json').write_text(json.dumps(meta,indent=2)+'\n')
