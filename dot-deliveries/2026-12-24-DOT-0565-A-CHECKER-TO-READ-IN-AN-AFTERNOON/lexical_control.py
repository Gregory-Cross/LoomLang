"""R2 actual-authority repeated-primitive copy test; mutant is never run as C."""
import pathlib,sys,json,re,hashlib,importlib.util
q=pathlib.Path(sys.argv[1]);src=q/'inputs';out=q/'delivery';old=next((src/'dot-deliveries').glob('*0562*'))
sys.path[:0]=[str(out),str(old)]
import checker
sys.argv=[sys.argv[0],str(src),str(q/'work'),sys.argv[2]]
import panel0553 as panel,panel as original
spec=importlib.util.spec_from_file_location('initial',q/'work/checker-first.py');initial=importlib.util.module_from_spec(spec);spec.loader.exec_module(initial)
# This exact source uses the repeated child exception of E3-a.
p=src/'compiler/m2/editions/E3/tests/documents/one-site-at-both-places-of-a-prim.json';d=json.loads(p.read_text());d['grant']['W']=4
raw=(json.dumps(d,separators=(',',':'))+'\n').encode();b=panel.a1_emit.emit(raw,'production')[0]
rows=checker.read_text(b,d)['rows'];assert rows[2]['binder']==5 and rows[10]['occ']==rows[5]['occ']=='y'
a=re.search(rb'(static const node nodes\[\]=\{)(.*?)(\};)',b,re.S);assert a
hits=list(re.finditer(rb'\{[^{}]+\}',a[2]));assert len(hits)==len(rows)
x=bytearray(a[2])
for i in sorted({2,7,8,10},reverse=True):
 changes={2:{11:'0',15:'10'},10:{11:'0'},7:{11:'0'},8:{11:'0'}}[i]
 v=hits[i].group()[1:-1].decode().split(',');assert len(v)==20
 for j,w in changes.items():v[j]=w
 x[hits[i].start():hits[i].end()]=('{'+','.join(v)+'}').encode()
z=b[:a.start(2)]+x+b[a.end(2):]
assert z.count(b'a1_release(r,&f,2,false)')==1
z=z.replace(b'a1_release(r,&f,2,false)',b'a1_release(r,&f,0,false)',1)
h=lambda b:hashlib.sha256(b).hexdigest()
print('C',h(b),h(z))
for o in ['ordinary','linked-exact']:
 status,actual=original.actual(raw,d,o);ok,rec=initial.examine(b,d,o);bad,wrong=initial.examine(z,d,o);repair,r=checker.examine(z,d,o);good,pred=checker.examine(b,d,o)
 print(o,status,'old healthy',ok,ok and rec==actual,'old mutant',bad,'old wrong vs actual',bad and wrong!=actual,'first diff',original.compare(wrong,actual) if bad else wrong.decode(),'repaired healthy',good,good and pred==actual,'repaired mutant',repair,r.decode() if not repair else h(r))
