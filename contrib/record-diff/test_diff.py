"""Synthetic pairs only; command: python -B test_diff.py. Also on Windows, there without a limit of memory."""
import hashlib,importlib.util,os,subprocess,sys,tempfile,json,pathlib
try:
 import resource
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
except (ImportError,AttributeError,ValueError,OSError) as e:print('NO MEMORY LIMIT SET: '+type(e).__name__+'. The tests go on without it.')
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
add('duplicate',b'{"x":1,"x":2}\n',b'{"x":3}\n','could not decode a unique-key JSON object','')
add('change-followed-by-old',r(a=1)+r(a=2),r(a=2)+r(a=1),'first path','')
add('line-limit',b'x'*(16*1024*1024+1),b'y'*(16*1024*1024+1),'first differing byte 1 on line 1','')
add('same-line-limit',b'x'*(16*1024*1024+1),b'x'*(16*1024*1024+1),'first unexamined byte position 16777218 may be EOF','')
add('mixed-observers',r(observer='ordinary'),r(observer='linked-exact'),'outside the same-observer contract','')
# One control for each repair of the last review. `both` cases say what must stand on each side, and what must not.
def side(y,which):return next((l for l in y.stdout.splitlines() if l.startswith(which+" from this side's record: ")),'')
def add_quote(first,second,event='add'):
 return r(event=event,requested=[24,None],fragments=[{'phase':'Quote','operand_headers':[first,second]}])
def head(ref,width,kind='natural'):
 return dict({'kind':kind,'reference':ref,'contribution':width},**({'width':width} if kind=='natural' else {}))
one=add_quote(head('u',1),head('u',1));two=add_quote(head('u',1),head('u',2));other=add_quote(head('u',1),head('v',2))
nohint="the headers on this side don't agree; no estimate"
MIB=16*1024*1024
def tuple_row(arity,reads,asked):return b'{"event":"tuple","fragments":[{"arity":'+arity+b',"contribution_reads":'+reads+b',"phase":"Quote"}],"requested":['+asked+b',0]}\n'
def reads(*xs):return json.dumps([{'contribution':c,'reference':n} for n,c in xs]).encode()
def size_row(c,asked):return b'{"event":"add","fragments":[{"operand_headers":[{"contribution":1,"kind":"natural","width":1},{"contribution":1,"kind":"natural","width":1}],"phase":"Quote"},{"construction":'+c+b',"phase":"SizePass"}],"requested":['+asked+b',0]}\n'
both=[
 ('one-name-two-widths',one,two,'conditional estimate W=24 ',nohint),
 ('one-name-two-widths-reversed',two,one,nohint,'conditional estimate W=24 '),
 ('two-names-two-widths',one,other,'conditional estimate W=24 ','conditional estimate W=28 '),
 ('one-name-two-kinds',add_quote(head('u',1,'tuple'),head('u',1),'compare'),add_quote(head('u',1),head('u',1),'compare'),nohint,'conditional estimate W='),
 ('one-name-two-reads',tuple_row(b'2',reads(('u',1),('u',1)),b'5'),tuple_row(b'2',reads(('u',1),('u',2)),b'5'),'conditional estimate W=5 C=3','two reads of one name on this side'),
 ('two-names-two-reads',tuple_row(b'2',reads(('u',1),('v',1)),b'5'),tuple_row(b'2',reads(('u',1),('v',2)),b'5'),'conditional estimate W=5 C=3','conditional estimate W=6 C=3'),
 ('1001-digit-arity',tuple_row(b'9'*1001,b'[]',b'0'),tuple_row(b'9'*1001,b'[]',b'1'),'price number length limit','price number length limit'),
 ('1001-digit-size',size_row(b'9'*1001,b'0'),size_row(b'9'*1001,b'1'),'price number length limit','price number length limit')]
lines=[
 ('border-LF-then-end',lambda:b'x'*MIB+b'\n',lambda:b'x'*MIB+b'\n','limit on line 1. Equal through byte 16777217. first unexamined byte position 16777218 may be EOF.'),
 ('border-LF-then-more',lambda:b'x'*MIB+b'\n{}\n',lambda:b'x'*MIB+b'\n[]\n','limit on line 1. Equal through byte 16777217. first unexamined byte position 16777218 may be EOF.'),
 ('border-no-LF',lambda:b'x'*(MIB+2),lambda:b'x'*(MIB+2),'limit on line 1. Equal through byte 16777217. first unexamined byte position 16777218 may be EOF.'),
 ('border-unequal',lambda:b'x'*MIB+b'y',lambda:b'x'*MIB+b'z','limit: first differing byte 16777217 on line 1'),
 ('lookahead-words',r(site='d.a')+r(site='d.b'),r(site='d.b')+r(site='d.a'),'One line ahead inspected on each side.'),
 ('who-decides',b'{"x":1}\n',b'{"x":2}\n','The edition decides. Comparison establishes no cause. Start SHA-256 (supplied bytes only): ')]
fails=0
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);(p/'s').write_text('{}')
 def run(**env):return subprocess.run([sys.executable,'-B',new,str(p/'s'),str(p/'a'),str(p/'b')],capture_output=True,text=True,timeout=30,env=dict(os.environ,**env))
 def say(name,ok,y=None):
  global fails
  print(name,'PASS' if ok else 'FAIL')
  if not ok:fails+=1;print(y.stdout[:900] if y else '',y.stderr[-300:] if y else '')
 for name,a,b,must,_ in cases:
  (p/'a').write_bytes(a);(p/'b').write_bytes(b)
  y=run()
  ok=y.returncode==0 and len(y.stdout.splitlines())<=10 and must in y.stdout
  if name=='mixed-observers':ok=ok and 'conditional estimate' not in y.stdout and 'Consult ' not in y.stdout
  if name=='change-followed-by-old':ok=ok and 'Possible omission' in y.stdout
  print(name,'PASS' if ok else 'FAIL')
  if not ok:fails+=1;print(y.stdout[:500],y.stderr[:100])
 for name,a,b,left,right in both:
  (p/'a').write_bytes(a);(p/'b').write_bytes(b);y=run()
  say(name,y.returncode==0 and left in side(y,'left') and right in side(y,'right') and all('conditional estimate' not in side(y,s) for s,m in (('left',left),('right',right)) if 'conditional' not in m),y)
 for name,a,b,must in lines:
  for f,data in (('a',a),('b',b)):(p/f).write_bytes(data() if callable(data) else data)
  y=run();say(name,y.returncode==0 and must in y.stdout,y)
 # A number that this Python may not convert costs the estimate, never the place of the difference.
 long=json.dumps([{'contribution':0,'reference':'u'}]).encode().replace(b'0',b'9'*641)
 (p/'a').write_bytes(tuple_row(b'1',long,b'0'));(p/'b').write_bytes(tuple_row(b'1',long,b'1'));y=run(PYTHONINTMAXSTRDIGITS='640')
 say('641-digits-where-640-convert',y.returncode==0 and 'sorted comparison (numbers by spelling): $["requested"][0]' in y.stdout and all('local decimal conversion limit. No estimate.' in side(y,s) for s in ('left','right')),y)
 spec=importlib.util.spec_from_file_location('record_diff',new);tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
 def deep(row):raise RecursionError
 tool.price=deep
 try:d=tool.compare({},p/'a',p/'b')
 except RecursionError:d={}
 say('nesting-in-an-estimate',d.get('field')=='$["requested"][0]' and d.get('left_price')==d.get('right_price')=='local comparison nesting limit. No estimate.')
 # The digest is that of the start, and both runs must have ended well.
 (p/'a').write_bytes(b'{"x":1}\n');(p/'b').write_bytes(b'{"x":2}\n')
 starts=(b'{}',b'{"different":true}');done=[]
 for s in starts:(p/'s').write_bytes(s);done.append(run())
 say('start-digest',all(y.returncode==0 and hashlib.sha256(s).hexdigest() in y.stdout for s,y in zip(starts,done)) and len({(y.stdout.splitlines() or [''])[0] for y in done})==1 and done[0].stdout.startswith('field: first differing byte 6 on line 1'),done[0])
 (p/'s').write_bytes(b' '*(MIB+1));y=run();say('start-too-long',y.returncode==0 and 'start size limit (16 MiB)' in y.stdout and y.stdout.count('(supplied bytes only): unavailable')==1,y)
sys.exit(bool(fails))
