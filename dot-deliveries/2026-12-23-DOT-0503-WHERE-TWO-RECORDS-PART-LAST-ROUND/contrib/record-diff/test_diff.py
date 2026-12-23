"""Synthetic pairs only; command: python -B test_diff.py."""
import subprocess,sys,tempfile,json,pathlib,resource
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
new=str(pathlib.Path(__file__).with_name("record-diff.py"))
base={'kind':'private-event','site':'d.n0','visit':1,'event':'literal'}
def line(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def r(**k):return line(dict(base,**k))
cases=[]
def add(name,a,b,must,oldbad):cases.append((name,a,b,must,oldbad))
for n in range(12):
 add('list-index-'+str(n),r(a=list(range(n))),r(a=list(range(n+1))),f'["a"][{n}]','a.length')
for n in range(10):
 add('numeric-spelling-'+str(n),b'{"a":'+str(n).encode()+b'.0}\n',b'{"a":'+str(n).encode()+b'e0}\n','["a"]','encoding:')
for n in range(8):
 a,b,c=r(site='d.a'+str(n),occurrence='a'),r(site='d.b'+str(n),occurrence='b'),r(site='d.c'+str(n),occurrence='c')
 add('swap-'+str(n),a+b+c,a+c+b,'Possible omission or change of order','missing-right')
 add('swap-mirror-'+str(n),a+c+b,a+b+c,'Possible omission or change of order','missing-right')
add('missing-last',r(),r()+r(site='d.last'),'d.last','transport:')
add('doubled-last',r()+r(),r(),'Unmatched line','transport:')
add('huge',b'{"a":'+b'9'*5000+b'}\n',b'{"a":'+b'8'*5000+b'}\n','["a"]','malformed JSON')
add('surrogate',b'{"\\ud800":1}\n',b'{"\\ud800":2}\n','["\\ud800"]','')
add('exponent',b'{"a":1e10000}\n',b'{"a":2e10000}\n','["a"]','encoding:')
add('null-header',r(event='add',requested=[1,2],fragments=[{'phase':'Quote','operand_headers':[None]}]),r(event='add',requested=[1,3],fragments=[{'phase':'Quote','operand_headers':[None]}]),"header evidence",'')
add('null-fragments',r(event='add',requested=[1,2],fragments=None),r(event='add',requested=[1,3],fragments=None),"no estimate",'')
add('name-list',r(definition=['d'],requested=[1,0]),r(definition=['e'],requested=[1,0]),'first path','')
add('newline-site',r(site='x\n'*20,a=1),r(site='x\n'*20,a=2),'first path','')
a=r(event='add',requested=[24,2],fragments=[{'phase':'Quote','operand_headers':[{'kind':'natural','width':1},{'kind':'natural','width':1}]},{'phase':'SizePass','construction':2}])
b=r(event='add',requested=[24,1],fragments=[{'phase':'Quote','operand_headers':[{'kind':'natural','width':1},{'kind':'natural','width':1}]},{'phase':'SizePass','construction':1}])
add('size-pass',a,b,'header evidence','requires actual operands or measured size')
# New controls: same old pairs are retained byte for byte; only changed diagnostic
# expectations differ, notably missing contributions now intentionally abstain.
add('empty-object',b'',b'{}\n','Left ended','')
h=[{'kind':'natural','width':1,'contribution':1}]*2
q={'phase':'Quote','operand_headers':h}
add('unmeasured',r(event='add',requested=[24,None],fragments=[q]),r(event='add',requested=[24,2],fragments=[q]),'no estimate','')
add('measured',r(event='add',requested=[24,2],fragments=[q,{'phase':'SizePass','construction':2}]),r(event='add',requested=[24,1],fragments=[q,{'phase':'SizePass','construction':1}]),'read SizePass construction','')
huge=b'9'*1001
x=b'{"event":"add","fragments":[{"phase":"Quote","operand_headers":[{"kind":"natural","width":'+huge+b',"contribution":'+huge+b'}]}],"requested":[0,0]}\n'
add('1001-price-digits',x,x.replace(b'"requested":[0,0]',b'"requested":[1,0]'),'price number length limit','')
g=[{'kind':'tuple','contribution':2},{'kind':'natural','width':1,'contribution':1}]
add('impossible-get',r(event='get',requested=[3,0],fragments=[{'phase':'Quote','operand_headers':g}]),r(event='get',requested=[4,0],fragments=[{'phase':'Quote','operand_headers':g}]),"headers on this side don't agree",'')
f=[{'phase':'Quote','arity':1,'contribution_reads':[]}]
add('refused-tuple',r(event='tuple',requested=[3,2],fragments=f),r(event='tuple',requested=[4,2],fragments=f),'no estimate','')
add('number-vs-text',b'{"x":1}\n',b'{"x":"1"}\n','left 1 | right "1"','')
add('depth-2000',b'{"x":'+b'['*2000+b'1'+b']'*2000+b'}\n',b'{}\n','nesting limit','')
add('duplicate',b'{"x":1,"x":2}\n',b'{"x":3}\n','cannot decode','')
add('change-followed-by-old',r(a=1)+r(a=2),r(a=2)+r(a=1),'first path','')
add('line-limit',b'x'*(16*1024*1024+1),b'y'*(16*1024*1024+1),'first differing byte 1 on line 1','')
add('same-line-limit',b'x'*(16*1024*1024+1),b'x'*(16*1024*1024+1),'first unexamined byte','')
add('mixed-observers',r(observer='ordinary'),r(observer='linked-exact'),'outside the same-observer contract','')
fails=0
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);(p/'s').write_text('{}')
 def run():return subprocess.run([sys.executable,'-B',new,str(p/'s'),str(p/'a'),str(p/'b')],capture_output=True,text=True,timeout=10)
 for name,a,b,must,_ in cases:
  (p/'a').write_bytes(a);(p/'b').write_bytes(b)
  y=run()
  ok=y.returncode==0 and len(y.stdout.splitlines())<=10 and must in y.stdout
  if name=='mixed-observers':ok=ok and 'conditional estimate' not in y.stdout and 'Consult ' not in y.stdout
  if name=='change-followed-by-old':ok=ok and 'Possible omission' in y.stdout
  print(name,'PASS' if ok else 'FAIL')
  if not ok:fails+=1;print(y.stdout[:500],y.stderr[:100])
 (p/'a').write_bytes(b'{"x":1}\n');(p/'b').write_bytes(b'{"x":2}\n')
 import hashlib
 first=run().stdout;(p/'s').write_text('{"different":true}');second=run().stdout
 ok=first!=second and hashlib.sha256((p/'s').read_bytes()).hexdigest() in second and 'first differing byte' in second
 print('start-digest','PASS' if ok else 'FAIL');fails+=not ok
sys.exit(bool(fails))
