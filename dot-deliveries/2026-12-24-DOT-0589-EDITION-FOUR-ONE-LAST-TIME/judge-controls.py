import pathlib,sys,importlib.util,hashlib,json,subprocess,tempfile,copy
q=pathlib.Path(sys.argv[1]).resolve()
t=q/'archive/compiler/m2/editions/E4/tests'
sp=importlib.util.spec_from_file_location('judge',t/'run.py');j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
sha=lambda b:hashlib.sha256(b).hexdigest()
def classify(want,expect_exit,code,out,err):
 v,why=j.judge((expect_exit,len(want),sha(want)),code,out,err)
 if (v=='incomplete' and out or why=='other bytes') and not want.startswith(out):
  own=j.own_stop(want,out) if expect_exit==0 else None
  if own:v='incomplete'
  elif v=='incomplete':v='different'
 return v
cases=[]
for p in (b'refused:',b'program:',b'document:',b'reader:'):
 cases.append(('prefix-'+p.decode(),b'',2,2,b'',p+b' reason','match'))
cases += [
 ('later-line',b'',2,2,b'',b'notice\nprogram: refused','match'),
 ('arbitrary-stderr',b'',2,2,b'',b'limit reached','incomplete'),
 ('blank',b'',2,2,b'',b' program: refused','incomplete'),
 ('upper',b'',2,2,b'',b'Program: refused','incomplete'),
 ('bom',b'',2,2,b'',b'\xef\xbb\xbfprogram: refused','incomplete'),
 ('utf16',b'',2,2,b'','program: refused'.encode('utf-16'),'incomplete'),
 ('admitted-explicit-refusal',b'{}\n',0,2,b'',b'program: refused','different'),
 ('admitted-nonrefusal',b'{}\n',0,2,b'',b'limit','incomplete'),
 ('whole-nonzero',b'{}\n',0,3,b'{}\n',b'limit','incomplete'),
 ('prefix-nonzero',b'{}\n',0,3,b'{',b'limit','incomplete'),
 ('wrong-prefix-nonzero',b'{}\n',0,3,b'[',b'limit','different'),
 ('short-exit-zero',b'{}\n',0,0,b'{',b'','different'),
 ('expected-refusal-no-exit',b'',2,3,b'',b'limit','incomplete'),
]
# Own-stop construction from tiny independent model start and scheduled variant.
d=dict(batch='judge589',start='call',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool={'x':1},admissions={'h':'x'},offered=['h'],builtin_pool=[],grant={'W':20,'C':20},declarations=[],program={'entry':'d','definitions':{'d':{'parameters':['p'],'sites':{'a':['local','d.p'],'r':['call','f',['a']]},'root':'r'},'f':{'parameters':['p'],'sites':{'a':['local','f.p']},'root':'a'}}},selection=['d','r',1])
def model(x,o):
 with tempfile.NamedTemporaryFile(dir=q) as f:
  f.write(json.dumps(x,separators=(',',':')).encode());f.flush()
  p=subprocess.run(['node',str(q/'delivery/model/blind.mjs'),f.name,o],capture_output=True,timeout=10)
  assert p.returncode==0,p.stderr
  return p.stdout
for o in ('ordinary','linked-exact'):
 want=model(d,o);s=copy.deepcopy(d);s['context']['schedule']={'selection':['d','r',1],'after':'hold','cause':'stack guard'};ordered=model(s,o)
 cases.append(('ordered-'+o,ordered,0,0,ordered,b'','match'))
 parts=[json.loads(l) for l in ordered.splitlines()]
 for x in parts:
  if 'start_context'in x:x['start_context']['schedule']='no-external-interruption'
 own=''.join(j.dump(x)+'\n' for x in parts).encode()
 cases.append(('own-whole-'+o,want,0,0,own,b'','incomplete'))
 cases.append(('own-prefix-'+o,want,0,3,own[:-17],b'','incomplete'))
 last=parts[-1];last['projection']['stop']['cause']='other'
 wrong=''.join(j.dump(x)+'\n' for x in parts).encode()
 cases.append(('own-wrong-projection-'+o,want,0,3,wrong,b'','different'))
 # Put a nonsemantic bad trailing byte after exact legitimate own stop prefix.
 cases.append(('own-wrong-tail-'+o,want,0,3,own+b'X',b'','different'))
for n,w,x,code,out,err,due in cases:
 got=classify(w,x,code,out,err)
 print(json.dumps(dict(name=n,expected=due,observed=got,exact=due==got,want_sha=sha(w),out_sha=sha(out))),flush=True)
