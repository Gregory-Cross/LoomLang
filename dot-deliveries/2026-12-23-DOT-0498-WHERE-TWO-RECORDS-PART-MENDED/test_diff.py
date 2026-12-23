"""Synthetic pairs only; command: python -B test_diff.py OLD NEW."""
import subprocess,sys,tempfile,json,pathlib,resource
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
old,new=sys.argv[1:]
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
add('doubled-last',r()+r(),r(),'Possible omission or extra final line','transport:')
add('huge',b'{"a":'+b'9'*5000+b'}\n',b'{"a":'+b'8'*5000+b'}\n','["a"]','malformed JSON')
add('surrogate',b'{"\\ud800":1}\n',b'{"\\ud800":2}\n','["\\ud800"]','')
add('exponent',b'{"a":1e10000}\n',b'{"a":2e10000}\n','["a"]','encoding:')
add('null-header',r(event='add',requested=[1,2],fragments=[{'phase':'Quote','operand_headers':[None]}]),r(event='add',requested=[1,3],fragments=[{'phase':'Quote','operand_headers':[None]}]),"can't be told",'')
add('null-fragments',r(event='add',requested=[1,2],fragments=None),r(event='add',requested=[1,3],fragments=None),"can't be told",'')
add('name-list',r(definition=['d'],requested=[1,0]),r(definition=['e'],requested=[1,0]),'first member','')
add('newline-site',r(site='x\n'*20,a=1),r(site='x\n'*20,a=2),'first member','')
a=r(event='add',requested=[24,2],fragments=[{'phase':'Quote','operand_headers':[{'kind':'natural','width':1},{'kind':'natural','width':1}]},{'phase':'SizePass','construction':2}])
b=r(event='add',requested=[24,1],fragments=[{'phase':'Quote','operand_headers':[{'kind':'natural','width':1},{'kind':'natural','width':1}]},{'phase':'SizePass','construction':1}])
add('size-pass',a,b,'read SizePass construction','requires actual operands or measured size')
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);(p/'s').write_text('{}')
 for name,a,b,must,oldbad in cases:
  (p/'a').write_bytes(a);(p/'b').write_bytes(b)
  def run(tool):return subprocess.run([sys.executable,'-B',tool,str(p/'s'),str(p/'a'),str(p/'b')],capture_output=True,text=True,timeout=10)
  x,y=run(old),run(new)
  oldfail=x.returncode!=0 or len(x.stdout.splitlines())>10 or bool(oldbad and oldbad in x.stdout) or (name=='surrogate' and 'input-error' in x.stdout)
  newpass=y.returncode==0 and len(y.stdout.splitlines())<=10 and must in y.stdout
  print(name,'old-fails='+str(oldfail),'new-pass='+str(newpass))
  if not newpass:print(y.stdout[:400],y.stderr[:100])
