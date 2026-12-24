import pathlib,sys,json,hashlib,tempfile,subprocess
q=pathlib.Path(sys.argv[1]).resolve();ref=pathlib.Path(sys.argv[2]).resolve()
d=dict(batch='dot589',start='length-bound',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool={'x':1},admissions={'h':'x'},offered=['h'],builtin_pool=[],grant={'W':20,'C':1},declarations=[],program={'entry':'d','definitions':{'d':{'parameters':['p'],'sites':{'a':['local','d.p']},'root':'a'}}},selection=['d','a',1])
b=json.dumps(d,separators=(',',':')).encode()
def desc(p):
 return dict(exit=p.returncode,bytes=len(p.stdout),sha=hashlib.sha256(p.stdout).hexdigest(),refusal=next((s.decode() for l in p.stderr.split(b'\n') for s in (b'refused:',b'program:',b'document:',b'reader:') if l.startswith(s)),None),stderr_sha=hashlib.sha256(p.stderr).hexdigest())
for n in (len(b),7999999,8000000,8000001):
 raw=b+b' '*(n-len(b))
 for o in ('ordinary','linked-exact'):
  with tempfile.NamedTemporaryFile(dir=q) as f:
   f.write(raw);f.flush();m=subprocess.run(['node',str(q/'delivery/model/blind.mjs'),f.name,o],capture_output=True,timeout=20)
  r=subprocess.run([str(ref),'dot589/length-bound',o,'program-stdin',str(n)],input=raw,capture_output=True,timeout=20)
  M,R=desc(m),desc(r)
  print(json.dumps(dict(length=n,observer=o,model=M,reference=R,match=M['exit']==R['exit'] and M['sha']==R['sha'] and (M['exit']!=2 or bool(M['refusal'] and R['refusal'])))),flush=True)
